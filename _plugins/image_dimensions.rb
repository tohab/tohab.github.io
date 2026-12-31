# frozen_string_literal: true

require 'cgi'
require 'pathname'
require 'uri'

module Jekyll
  # Adds width and height to local <img> tags that have neither, so the browser
  # reserves the space before an image loads and the page doesn't jump. Also
  # lazy-loads every post image after the first.
  #
  # It runs on the written site, so it covers Markdown images, layouts and the
  # prebuilt Tutor pages alike. Only the <img> tags change. Sizes come from the
  # file headers, without ImageMagick or a gem.
  #
  # `--img-ratio` lets the stylesheet cap an image's height without distorting
  # it (see "Responsive images" in _sass/_base.scss).
  module ImageDimensions
    SKIPPED = 'script|style|pre|code|textarea|template'
    # Comments and SKIPPED elements match first, so the images in them are left alone.
    TOKEN = %r{<!--.*?-->|<(?<skipped>#{SKIPPED})\b.*?</\k<skipped>\s*>|(?<img><img\b(?:[^>"']|"[^"]*"|'[^']*')*>)}mi.freeze
    ATTRIBUTE = /([^\s=>"'\/]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s>]+))?/m.freeze
    POST_BODY = /class="[^"]*\bpost-content\b/.freeze
    # CSS pixels per SVG length unit. Relative units have no fixed size.
    SVG_UNITS = { '' => 1.0, 'px' => 1.0, 'pt' => 96 / 72.0, 'pc' => 16.0, 'in' => 96.0, 'cm' => 96 / 2.54, 'mm' => 96 / 25.4 }.freeze
    # JPEG "start of frame" markers. C4, C8 and CC mean something else.
    JPEG_FRAMES = ((0xC0..0xCF).to_a - [0xC4, 0xC8, 0xCC]).freeze

    module_function

    def process_site(site)
      root = Pathname.new(site.dest)
      posts = site.posts.docs.to_h { |post| [post.destination(site.dest), true] }
      resolver = Resolver.new(root, baseurl: site.config['baseurl'], url: site.config['url'])

      root.glob('**/*.html').each do |path|
        html = path.read(encoding: 'UTF-8')
        next unless html.valid_encoding? && html.match?(/<img\b/i)

        result = rewrite(html, lazy: posts.key?(path.to_s)) { |src| resolver.size(src, path.dirname) }
        path.binwrite(result) unless result == html
      end
    end

    # Yields each local image's src and expects [width, height] or nil.
    def rewrite(html, lazy: false)
      body_start = lazy ? html.index(POST_BODY) : nil
      body_images = 0

      html.gsub(TOKEN) do |token|
        match = Regexp.last_match
        next token unless match[:img]

        attributes = parse(token)
        next token if attributes['class'].to_s.split.include?('emoji')

        in_body = body_start && match.begin(0) > body_start
        body_images += 1 if in_body
        added = {}
        added.merge!('loading' => 'lazy', 'decoding' => 'async') if in_body && body_images > 1 && !attributes.key?('loading')
        added.delete('decoding') if attributes.key?('decoding')

        size = yield(attributes['src'].to_s) unless attributes.key?('width') || attributes.key?('height')
        if size
          width, height = size.map { |length| [length.round, 1].max }
          added = { 'width' => width, 'height' => height }.merge(added)
          ratio = "--img-ratio:#{(size[0].to_f / size[1]).round(4)}"
          if attributes['style']
            token = token.sub(/(\sstyle\s*=\s*["'])/i) { "#{Regexp.last_match(1)}#{ratio};" }
          else
            added['style'] = ratio
          end
        end
        next token if added.empty?

        token.sub(/\s*(\/?>)\z/) { "#{added.map { |name, value| %( #{name}="#{value}") }.join}#{Regexp.last_match(1)}" }
      end
    end

    def parse(tag)
      tag.sub(/\A<img/i, '').scan(ATTRIBUTE).to_h do |name, value|
        [name.downcase, CGI.unescapeHTML(value.to_s.delete_prefix('"').delete_suffix('"').delete_prefix("'").delete_suffix("'"))]
      end
    end

    # Natural size in CSS pixels, or nil when the file has no fixed size.
    def measure(path)
      data = File.binread(path)
      size =
        if data.start_with?("\x89PNG".b) then data[16, 8]&.unpack('N2')
        elsif data.start_with?('GIF8') then data[6, 4]&.unpack('v2')
        elsif data.start_with?('RIFF') && data[8, 4] == 'WEBP' then webp_size(data)
        elsif data.start_with?("\xFF\xD8".b) then jpeg_size(data)
        elsif File.extname(path).casecmp?('.svg') then svg_size(data)
        end
      size if size && size.length == 2 && size.all? { |length| length&.positive? }
    end

    def webp_size(data)
      case data[12, 4]
      when 'VP8 ' then data[26, 4]&.unpack('v2')&.map { |length| length & 0x3FFF }
      when 'VP8L'
        bits = data[21, 4]&.unpack1('V')
        bits && [(bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1]
      when 'VP8X'
        bytes = data[24, 6]&.bytes
        bytes&.length == 6 ? bytes.each_slice(3).map { |low, mid, high| (low | (mid << 8) | (high << 16)) + 1 } : nil
      end
    end

    def jpeg_size(data)
      offset = 2
      sideways = false
      while offset + 4 <= data.bytesize
        return nil unless data.getbyte(offset) == 0xFF

        marker = data.getbyte(offset + 1)
        if marker == 0xFF # padding
          offset += 1
          next
        end
        length = data[offset + 2, 2].unpack1('n')
        if JPEG_FRAMES.include?(marker)
          size = data[offset + 5, 4]&.unpack('n2') # height, then width
          return size && (sideways ? size : size.reverse)
        end
        sideways ||= exif_sideways?(data[offset + 4, length - 2].to_s) if marker == 0xE1
        offset += 2 + length
      end
      nil
    end

    # Browsers rotate photos by their EXIF orientation; 5 to 8 swap the sides.
    def exif_sideways?(segment)
      return false unless segment.start_with?("Exif\0\0".b)

      tiff = segment[6..]
      short, long = tiff.start_with?('II') ? %w[v V] : %w[n N]
      directory = tiff[4, 4]&.unpack1(long)
      count = directory && tiff[directory, 2]&.unpack1(short)
      count.to_i.times do |index|
        entry = tiff[directory + 2 + (index * 12), 12]
        return false unless entry&.bytesize == 12
        return entry[8, 2].unpack1(short).between?(5, 8) if entry[0, 2].unpack1(short) == 0x0112
      end
      false
    end

    def svg_size(data)
      root = data.dup.force_encoding('UTF-8').scrub[/<svg\b[^>]*>/m]
      return nil unless root

      %w[width height].map do |name|
        length = root.match(/\s#{name}\s*=\s*["']\s*([\d.]+)\s*([a-z%]*)\s*["']/i)
        scale = length && SVG_UNITS[length[2].downcase]
        scale && (length[1].to_f * scale)
      end
    end

    # Finds the built file behind an image URL and remembers its size.
    class Resolver
      def initialize(root, baseurl: nil, url: nil)
        @root = Pathname.new(root)
        @baseurl = baseurl.to_s.chomp('/')
        @url = url.to_s.chomp('/')
        @sizes = {}
      end

      def size(src, directory)
        path = locate(src, Pathname.new(directory))
        return nil unless path

        @sizes.fetch(path) { @sizes[path] = path.file? ? ImageDimensions.measure(path.to_s) : nil }
      end

      private

      def locate(src, directory)
        src = src.strip
        src = src.delete_prefix(@url) if !@url.empty? && src.start_with?("#{@url}/")
        return nil if src.empty? || src.start_with?('//') || src.match?(/\A[a-z][a-z0-9+.-]*:/i)

        name = URI::DEFAULT_PARSER.unescape(src.split(/[?#]/, 2).first.to_s).force_encoding('UTF-8')
        return nil if name.empty? || name.include?("\0") || !name.valid_encoding?

        if name.start_with?('/')
          name = name.delete_prefix(@baseurl) if !@baseurl.empty? && name.start_with?("#{@baseurl}/")
          path = @root.join(name.delete_prefix('/'))
        else
          path = directory.join(name)
        end
        path = path.cleanpath
        path if path.to_s.start_with?("#{@root.cleanpath}/")
      end
    end
  end
end

Jekyll::Hooks.register :site, :post_write do |site|
  Jekyll::ImageDimensions.process_site(site)
end
