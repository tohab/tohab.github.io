#!/usr/bin/env ruby
# frozen_string_literal: true

require 'date'
require 'digest'
require 'json'
require 'nokogiri'
require 'open3'
require 'pathname'
require 'set'
require 'uri'
require 'yaml'

class SiteCheck
  CORE_ROUTES = {
    '/' => 'index.html',
    '/blog/' => 'blog/index.html',
    '/music/' => 'music/index.html',
    '/work/' => 'work/index.html',
    '/etc/' => 'etc/index.html',
    '/etc/tutor/' => 'etc/tutor/index.html',
    '/tree/' => 'tree/index.html'
  }.freeze

  CORE_NAV_HREFS = %w[/blog/ /music/ /work/ /etc/ /etc/tutor/].freeze

  IMAGE_EXTENSIONS = %w[.png .jpg .jpeg .gif .webp .svg .ico].freeze

  # TODO: homepage redesign left assets/img/home/sapiens-first-mark.png unused.
  # Keep it allowlisted until a content decision uses or removes the file.
  UNUSED_IMAGE_ALLOWLIST = Set['assets/img/home/sapiens-first-mark.png'].freeze

  LEGACY_ASSET_PATHS = %w[
    /assets/img/prof_pic.png
    /assets/img/annotated-banner.png
    /assets/img/template_error.png
    /assets/js/collapsible-panels.js
    /assets/js/bibsearch.js
    /assets/js/blog-hover-previews.js
    /assets/js/masonry.js
    /assets/js/typograms.js
    /assets/js/highlight-search-term.js
    /assets/js/jupyter_new_tab.js
    /assets/js/game-panel-controller.js
    /assets/js/escher-raycaster-game.js
    /assets/css/academicons.min.css
    /assets/css/mdb.min.css
    /assets/css/jupyter.css
    /assets/css/jupyter-grade3.css
    /assets/css/jupyter-monokai.css
  ].freeze

  RESPONSIVE_CSS_MARKERS = [
    'max-width:767.98px',
    'max-width:860px',
    'max-width:640px'
  ].freeze

  attr_reader :errors, :broken_links

  def initialize(destination, source: File.expand_path('..', __dir__))
    @destination = Pathname.new(destination).expand_path
    @source = Pathname.new(source).expand_path
    @errors = []
    @broken_links = Hash.new { |hash, key| hash[key] = Set.new }
    @scripts = {}
    config_path = @source.join('_config.yml')
    config = config_path.file? ? YAML.safe_load(config_path.read) : {}
    host = URI(config.fetch('url', 'https://site.invalid')).host.delete_prefix('www.')
    @hosts = Set['site.invalid', host, 'www.' + host]
  end

  def run
    %w[
      index.html blog/index.html blog/page/2/index.html music/index.html work/index.html
      etc/index.html etc/tutor/index.html etc/games/index.html etc/films/index.html
      resume/index.html secret/index.html tree/index.html tutor/index.html feed.xml sitemap.xml
    ].each do |path|
      errors << "Missing required output: #{path}" unless @destination.join(path).file?
    end
    %w[rcg rcg/index.html rcg-apply rcg-apply/index.html assets/rcg].each do |path|
      errors << "Unpublished RCG output: #{path}" if @destination.join(path).exist?
    end
    %w[bin scripts tests docs secret_plain requirements.txt Gemfile Gemfile.lock .ruby-version].each do |path|
      errors << "Development/private file in output: #{path}" if @destination.join(path).exist?
    end
    errors << 'Old Gemfile in output' if @destination.join('old Gemfile').exist?

    @destination.glob('**/*.html').each do |path|
      next if path.relative_path_from(@destination).to_s.start_with?('assets/')

      html = path.read
      document = Nokogiri::HTML(html)
      route = '/' + path.relative_path_from(@destination).to_s.sub(/index\.html\z/, '')
      document.css('a[href], img[src], script[src], link[href], iframe[src], source[src], video[src], audio[src]').each do |element|
        check_link(element['href'] || element['src'], route)
      end
      document.css('[srcset]').each do |element|
        element['srcset'].to_s.split(',').each do |candidate|
          check_link(candidate.strip.split(/\s+/, 2).first, route)
        end
      end
      check_legacy_references(html, path.relative_path_from(@destination).to_s)
      document.css('script:not([src])').each do |script|
        next unless ['', 'text/javascript', 'application/javascript', 'module'].include?(script['type'].to_s)
        code = script.content
        next if code.strip.empty?
        @scripts[Digest::SHA256.hexdigest(code)] ||= [code, route, script['type'] == 'module']
      end
    end

    check_css_links
    broken_links.each do |target, routes|
      errors << "Missing internal target #{target} (from #{routes.to_a.first})"
    end
    check_javascript
    check_pagination
    check_rcg_sitemap
    check_beacon
    check_published_tests
    check_tutor_sitemap
    check_core_pages
    check_legacy_tutor_output
    check_unused_images
    check_css_sanity
    errors.empty?
  end

  private

  def check_link(raw, route)
    return if raw.to_s.empty? || raw.start_with?('#')

    # URI only accepts ASCII, while older posts contain literal Unicode paths.
    escaped = raw.gsub(/[^\x21-\x7E]/) { |char| char.bytes.map { |byte| '%%%02X' % byte }.join }
    uri = URI.join('https://site.invalid' + route, escaped)
    return unless %w[http https].include?(uri.scheme) && @hosts.include?(uri.host)
    target = uri.path
    target = URI::DEFAULT_PARSER.unescape(target)
    return if target.end_with?('.map')

    file = @destination.join(target.delete_prefix('/')).cleanpath
    return if file.file? || file.join('index.html').file?

    @broken_links[target] << route
  rescue URI::InvalidURIError => e
    errors << "Invalid URL in #{route}: #{e.message}"
  end

  def check_css_links
    @destination.glob('**/*.css').each do |path|
      relative = path.relative_path_from(@destination).to_s
      css_route = '/' + relative
      path.read.scan(/url\(\s*(['"]?)(.*?)\1\s*\)/i).each do |_, raw|
        cleaned = raw.to_s.strip.gsub(/\A['"]|['"]\z/, '')
        next if cleaned.empty? || cleaned.start_with?('data:', '#')

        check_link(cleaned, css_route)
      end
    end
  end

  def check_javascript
    @scripts.each_value do |code, route, is_module|
      _stdout, stderr, status = Open3.capture3('node', '--check', "--input-type=#{is_module ? 'module' : 'commonjs'}", stdin_data: code)
      next if status.success?
      # Never print script contents: encrypted pages can contain large payloads.
      message = stderr.lines.find { |line| line.start_with?('SyntaxError:') }&.strip || 'syntax check failed'
      errors << "Inline JavaScript in #{route}: #{message}"
    end
  end

  def check_pagination
    path = @destination.join('blog/index.html')
    return unless path.file?
    blog = Nokogiri::HTML(path.read)
    config = YAML.safe_load(@source.join('_pages/blog.md').read.split(/^---\s*$/, 3)[1], permitted_classes: [Date, Time])
    expected = config.fetch('pagination').fetch('per_page')
    errors << "Blog should show #{expected} posts per page" unless blog.css('.post-list > li').length == expected
  end

  def check_rcg_sitemap
    sitemap = @destination.join('sitemap.xml')
    errors << 'RCG must stay out of the sitemap' if sitemap.file? && Nokogiri::XML(sitemap.read).xpath('//*[local-name()="loc"]').any? { |loc| URI(loc.text).path == '/rcg/' }
  end

  def check_beacon
    @destination.glob('**/*.html').each do |path|
      relative = path.relative_path_from(@destination).to_s
      next if relative.start_with?('assets/')

      html = path.read
      # Redirect stubs do not carry analytics: /meet/ and legacy /tutor/ pages.
      next if relative == 'meet/index.html' || relative.start_with?('tutor/')
      next if html.include?('http-equiv="refresh"') || html.include?("http-equiv='refresh'")
      next if html.include?('cloudflareinsights.com/beacon.min.js') && html.include?('data-cf-beacon')

      errors << "Missing Cloudflare beacon: #{relative}"
    end
  end

  def check_published_tests
    @destination.glob('**/*.test.mjs').each do |path|
      errors << "Published test file: #{path.relative_path_from(@destination)}"
    end
    @destination.glob('**/flashcards/tests/**/*').each do |path|
      next unless path.file?
      errors << "Published flashcards test path: #{path.relative_path_from(@destination)}"
    end
  end

  def check_tutor_sitemap
    sitemap = @destination.join('sitemap.xml')
    return unless sitemap.file?

    Nokogiri::XML(sitemap.read).xpath('//*[local-name()="loc"]').each do |loc|
      path = URI(loc.text).path
      errors << "Legacy Tutor redirect must stay out of the sitemap: #{path}" if path == '/tutor/' || path.start_with?('/tutor/')
    end
  end

  def check_core_pages
    CORE_ROUTES.each do |route, relative|
      path = @destination.join(relative)
      next unless path.file?

      document = Nokogiri::HTML(path.read)
      title = document.at_css('title')&.text.to_s.strip
      errors << "Empty title on #{route}" if title.empty?

      main = document.at_css('[role="main"], main, .home, #family-tree')
      container = main || document.at_css('body')
      main_text = container&.text.to_s.gsub(/\s+/, ' ').strip
      has_media = container&.css('img, svg, video, canvas, picture')&.any?
      errors << "Empty main content on #{route}" if main_text.empty? && !has_media

      nav = document.at_css('#navbar')
      if nav.nil?
        errors << "Missing nav on #{route}"
        next
      end

      hrefs = nav.css('a[href]').map { |anchor| normalize_href(anchor['href']) }
      CORE_NAV_HREFS.each do |href|
        errors << "Missing nav link #{href} on #{route}" unless hrefs.include?(href)
      end
    end
  end

  def check_legacy_references(html, relative)
    LEGACY_ASSET_PATHS.each do |legacy|
      errors << "Legacy deleted asset referenced in #{relative}: #{legacy}" if html.include?(legacy)
    end
    return if relative.start_with?('tutor/')
    return unless html.match?(%r{(?:href|src)=["'](?:https?://[^/"']+)?/tutor(?:/|["'])})

    errors << "Legacy /tutor/ URL in #{relative}"
  end

  def check_legacy_tutor_output
    tutor_root = @destination.join('tutor')
    return unless tutor_root.directory?

    tutor_root.find.each do |path|
      next unless path.file?
      relative = path.relative_path_from(@destination).to_s
      next if relative.end_with?('.html')

      errors << "Legacy Tutor asset copied into redirect tree: #{relative}"
    end
  end

  def check_unused_images
    referenced = referenced_image_paths
    image_roots = [@destination.join('assets/img')]
    source_images = @source.join('assets/img')
    image_roots << source_images if source_images.directory?

    seen = Set.new
    image_roots.each do |root|
      next unless root.directory?

      root.find.each do |path|
        next unless path.file?
        next unless IMAGE_EXTENSIONS.include?(path.extname.downcase)

        relative =
          if path.to_s.start_with?(@destination.to_s)
            path.relative_path_from(@destination).to_s
          else
            path.relative_path_from(@source).to_s
          end
        next if relative.start_with?('assets/img/raw/', 'assets/img/defunct/', 'assets/img/rcg/', 'assets/rcg/')
        next if seen.include?(relative)

        seen << relative
        next if UNUSED_IMAGE_ALLOWLIST.include?(relative)
        next if referenced.include?(relative)

        errors << "Unreferenced image: #{relative}"
      end
    end
  end

  def referenced_image_paths
    referenced = Set.new
    scan_roots = [@destination]
    %w[_pages _posts _layouts _includes _data _games _config.yml].each do |entry|
      path = @source.join(entry)
      scan_roots << path if path.exist?
    end

    scan_roots.each do |root|
      files = root.file? ? [root] : root.find.select(&:file?)
      files.each do |path|
        next unless path.extname.downcase.match?(/\.(html|css|js|xml|json|txt|md|yml|yaml|liquid|svg)\z/) || path.basename.to_s == '_config.yml'

        text = path.read
        text.scan(%r{(?:/)?assets/img/[A-Za-z0-9._\-/ %]+}).each do |match|
          referenced << match.delete_prefix('/').split(/[?#]/, 2).first
        end
      rescue ArgumentError
        next
      end
    end
    referenced
  end

  def check_css_sanity
    css_path = @destination.join('assets/css/main.css')
    unless css_path.file?
      errors << 'Missing built CSS: assets/css/main.css'
      return
    end

    css = css_path.read
    tabler_faces = css.scan(/@font-face\{[^}]*tabler-icons[^}]*\}/i)
    tabler_faces = css.scan(/@font-face\s*\{[^}]*tabler-icons[^}]*\}/i) if tabler_faces.empty?
    errors << "Duplicate Tabler icon font declarations: #{tabler_faces.length}" unless tabler_faces.length == 1

    RESPONSIVE_CSS_MARKERS.each do |marker|
      compact = css.gsub(/\s+/, '')
      errors << "Missing responsive CSS rule: #{marker}" unless compact.include?(marker.delete(' '))
    end
  end

  def normalize_href(raw)
    return '' if raw.to_s.empty?

    uri = URI.parse(raw)
    path = uri.path.to_s
    path = "/#{path}" unless path.start_with?('/')
    path.end_with?('/') || path.include?('.') ? path : "#{path}/"
  rescue URI::InvalidURIError
    raw.to_s
  end
end

if $PROGRAM_NAME == __FILE__
  check = SiteCheck.new(ARGV.fetch(0, '_site'))
  if check.run
    puts 'Site checks passed (including pagination, internal links, JavaScript syntax, unpublished RCG output, Cloudflare beacon, published tests, Tutor sitemap, core routes/nav, unused images, and CSS sanity).'
  else
    warn check.errors.join("\n")
    exit 1
  end
end
