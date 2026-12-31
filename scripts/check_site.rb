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
  # The painted blog banner is kept so `banner: painted` in _pages/blog.md can bring it back.
  # The ferry photo is a spare for the home page's Connect section (_data/home.yml).
  UNUSED_IMAGE_ALLOWLIST = Set[
    'assets/img/home/sapiens-first-mark.png',
    'assets/img/blog-banner.png',
    'assets/img/home/penghu-ferry.webp'
  ].freeze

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

  # Tabler and Font Awesome class names, drawn by _sass/_icons.scss.
  ICON_CLASS = /\A(?:ti|fa)-[a-z0-9-]+\z/
  ICON_FONT_GLOB = '**/{tabler-icons,fa-brands,fa-regular,fa-solid}*.{woff,woff2,ttf,otf,eot}'

  RESPONSIVE_CSS_MARKERS = [
    'max-width:767.98px',
    'max-width:860px',
    'max-width:640px'
  ].freeze

  TUTOR_WORD_RATCHET_PATH = 'scripts/tutor_word_ratchets.json'
  TUTOR_CHAPTER_GLOBS = [
    'tutor_src/content/*/chapters/*.md',
    'tutor_src/content/*/safety.md',
    'tutor_src/content/*/roadmap.md'
  ].freeze
  TUTOR_WORD_COUNT_ALGORITHM = 'utf8-frontmatter-stripped-whitespace-tokens'

  attr_reader :errors, :broken_links

  def initialize(destination, source: File.expand_path('..', __dir__))
    @destination = Pathname.new(destination).expand_path
    @source = Pathname.new(source).expand_path
    @errors = []
    @broken_links = Hash.new { |hash, key| hash[key] = Set.new }
    @scripts = {}
    @icons = {}
    config_path = @source.join('_config.yml')
    config = config_path.file? ? YAML.safe_load(config_path.read) : {}
    host = URI(config.fetch('url', 'https://site.invalid')).host.delete_prefix('www.')
    @hosts = Set['site.invalid', host, 'www.' + host]
  end

  def self.tutor_chapter_word_count(text)
    body = text.to_s.sub(/\A---\r?\n.*?\r?\n---\r?\n/m, '')
    body.scan(/\S+/).length
  end

  def self.discover_tutor_chapters(source)
    root = Pathname.new(source).expand_path
    TUTOR_CHAPTER_GLOBS.flat_map { |glob| root.glob(glob) }
                       .select(&:file?)
                       .map { |path| path.relative_path_from(root).to_s }
                       .uniq
                       .sort
  end

  def run
    %w[
      index.html blog/index.html blog/page/2/index.html music/index.html work/index.html
      etc/index.html etc/tutor/index.html etc/games/index.html etc/films/index.html
      resume/index.html secret/index.html tree/index.html tutor/index.html feed.xml sitemap.xml
    ].each do |path|
      add_error("Missing required output: #{path}", "rebuild with bash bin/build and confirm #{path} exists in the destination") unless @destination.join(path).file?
    end
    %w[rcg rcg/index.html rcg-apply rcg-apply/index.html assets/rcg].each do |path|
      add_error("Unpublished RCG output: #{path}", 'keep RCG unpublished: published: false on _pages/rcg.md and _pages/rcg-apply.html, and exclude assets/rcg/ in _config.yml') if @destination.join(path).exist?
    end
    %w[bin scripts tests docs secret_plain requirements.txt Gemfile Gemfile.lock .ruby-version].each do |path|
      add_error("Development/private file in output: #{path}", "exclude #{path} from the Jekyll build in _config.yml so it never ships in _site") if @destination.join(path).exist?
    end
    add_error('Old Gemfile in output', 'delete "old Gemfile" from the source tree or exclude it in _config.yml') if @destination.join('old Gemfile').exist?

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
      document.css('[class]').each { |element| collect_icons(element['class'], route) }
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
      add_error("Missing internal target #{target} (from #{routes.to_a.first})", "restore the missing file or update the link on #{routes.to_a.first} so #{target} resolves in the built site")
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
    check_icons
    check_tutor_word_ratchets
    errors.empty?
  end

  private

  def add_error(message, fix)
    errors << "#{message} fix: #{fix}"
  end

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
    add_error("Invalid URL in #{route}: #{e.message}", "repair the malformed href/src on #{route}")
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
      add_error("Inline JavaScript in #{route}: #{message}", "fix the inline script syntax on #{route}")
    end
  end

  def check_pagination
    path = @destination.join('blog/index.html')
    return unless path.file?
    blog = Nokogiri::HTML(path.read)
    config = YAML.safe_load(@source.join('_pages/blog.md').read.split(/^---\s*$/, 3)[1], permitted_classes: [Date, Time])
    expected = config.fetch('pagination').fetch('per_page')
    add_error("Blog should show #{expected} posts per page", "restore pagination.per_page in _pages/blog.md and keep .post-list showing #{expected} posts") unless blog.css('.post-list > li').length == expected
  end

  def check_rcg_sitemap
    sitemap = @destination.join('sitemap.xml')
    add_error('RCG must stay out of the sitemap', 'keep _pages/rcg.md unpublished so /rcg/ is omitted from sitemap.xml') if sitemap.file? && Nokogiri::XML(sitemap.read).xpath('//*[local-name()="loc"]').any? { |loc| URI(loc.text).path == '/rcg/' }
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

      add_error("Missing Cloudflare beacon: #{relative}", "include the Cloudflare beacon snippet on #{relative}")
    end
  end

  def check_published_tests
    @destination.glob('**/*.test.mjs').each do |path|
      add_error("Published test file: #{path.relative_path_from(@destination)}", 'exclude **/*.test.mjs from the Jekyll build in _config.yml')
    end
    @destination.glob('**/flashcards/tests/**/*').each do |path|
      next unless path.file?
      add_error("Published flashcards test path: #{path.relative_path_from(@destination)}", 'exclude **/flashcards/tests/** from the Jekyll build in _config.yml')
    end
  end

  def check_tutor_sitemap
    sitemap = @destination.join('sitemap.xml')
    return unless sitemap.file?

    Nokogiri::XML(sitemap.read).xpath('//*[local-name()="loc"]').each do |loc|
      path = URI(loc.text).path
      add_error("Legacy Tutor redirect must stay out of the sitemap: #{path}", 'keep /tutor/ redirects out of sitemap.xml; publish Tutor books under /etc/tutor/') if path == '/tutor/' || path.start_with?('/tutor/')
    end
  end

  def check_core_pages
    CORE_ROUTES.each do |route, relative|
      path = @destination.join(relative)
      next unless path.file?

      document = Nokogiri::HTML(path.read)
      title = document.at_css('title')&.text.to_s.strip
      add_error("Empty title on #{route}", "set a non-empty <title> on #{route}") if title.empty?

      main = document.at_css('[role="main"], main, .home, #family-tree')
      container = main || document.at_css('body')
      main_text = container&.text.to_s.gsub(/\s+/, ' ').strip
      has_media = container&.css('img, svg, video, canvas, picture')&.any?
      add_error("Empty main content on #{route}", "restore visible main content or media on #{route}") if main_text.empty? && !has_media

      nav = document.at_css('#navbar')
      if nav.nil?
        add_error("Missing nav on #{route}", "restore #navbar on #{route}")
        next
      end

      hrefs = nav.css('a[href]').map { |anchor| normalize_href(anchor['href']) }
      CORE_NAV_HREFS.each do |href|
        add_error("Missing nav link #{href} on #{route}", "add #{href} to #navbar on #{route}") unless hrefs.include?(href)
      end
    end
  end

  def check_legacy_references(html, relative)
    LEGACY_ASSET_PATHS.each do |legacy|
      add_error("Legacy deleted asset referenced in #{relative}: #{legacy}", "remove the #{legacy} reference from #{relative} or restore a current replacement asset") if html.include?(legacy)
    end
    return if relative.start_with?('tutor/')
    return unless html.match?(%r{(?:href|src)=["'](?:https?://[^/"']+)?/tutor(?:/|["'])})

    add_error("Legacy /tutor/ URL in #{relative}", "point #{relative} at /etc/tutor/ instead of /tutor/")
  end

  def check_legacy_tutor_output
    tutor_root = @destination.join('tutor')
    return unless tutor_root.directory?

    tutor_root.find.each do |path|
      next unless path.file?
      relative = path.relative_path_from(@destination).to_s
      next if relative.end_with?('.html')

      add_error("Legacy Tutor asset copied into redirect tree: #{relative}", 'keep /tutor/ as HTML redirect stubs only; publish Tutor assets under /etc/tutor/')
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

        add_error("Unreferenced image: #{relative}", "reference #{relative} from a published page or remove the unused file")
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
      add_error('Missing built CSS: assets/css/main.css', 'rebuild with bash bin/build so assets/css/main.css is written to the destination')
      return
    end

    css = css_path.read
    RESPONSIVE_CSS_MARKERS.each do |marker|
      compact = css.gsub(/\s+/, '')
      add_error("Missing responsive CSS rule: #{marker}", "restore the #{marker} responsive rule in the site CSS") unless compact.include?(marker.delete(' '))
    end
  end

  def collect_icons(classes, route)
    classes.split.grep(ICON_CLASS).each { |icon| @icons[icon] ||= route }
  end

  def check_icons
    # Scripts add icons too, such as the copy button on code blocks.
    @destination.glob('assets/js/*.js').each do |path|
      path.read.scan(/class=\\?["']([^"']+)/).each { |(classes)| collect_icons(classes, "/assets/js/#{path.basename}") }
    end

    css_path = @destination.join('assets/css/main.css')
    css = css_path.file? ? css_path.read : ''
    @icons.each do |icon, route|
      next if css.match?(/\.#{Regexp.escape(icon)}(?![\w-])/)

      add_error("Icon has no style: #{icon} (from #{route})", "add #{icon} to _sass/_icons.scss, or use one of the icons already there")
    end

    @destination.glob(ICON_FONT_GLOB).each do |path|
      add_error("Icon font in output: #{path.relative_path_from(@destination)}", 'exclude the font in _config.yml; icons are inline SVGs in _sass/_icons.scss')
    end
  end

  def check_tutor_word_ratchets
    chapters = self.class.discover_tutor_chapters(@source)
    baseline_path = @source.join(TUTOR_WORD_RATCHET_PATH)
    return if chapters.empty? && !baseline_path.file?

    unless baseline_path.file?
      add_error(
        "Missing Tutor word-count ratchet file: #{TUTOR_WORD_RATCHET_PATH}",
        "commit #{TUTOR_WORD_RATCHET_PATH} with the current word-count ceiling for every Tutor chapter"
      )
      return
    end

    begin
      payload = JSON.parse(baseline_path.read)
    rescue JSON::ParserError => e
      add_error(
        "Invalid Tutor word-count ratchet JSON: #{e.message}",
        "repair #{TUTOR_WORD_RATCHET_PATH} so it is valid JSON with a chapters object of path-to-integer ceilings"
      )
      return
    end

    unless payload.is_a?(Hash) && payload['chapters'].is_a?(Hash)
      add_error(
        "Tutor word-count ratchet file must contain a chapters object: #{TUTOR_WORD_RATCHET_PATH}",
        "set #{TUTOR_WORD_RATCHET_PATH} chapters to a map of Tutor chapter paths to integer word-count ceilings"
      )
      return
    end

    algorithm = payload['algorithm'].to_s
    unless algorithm.empty? || algorithm == TUTOR_WORD_COUNT_ALGORITHM
      add_error(
        "Tutor word-count ratchet algorithm mismatch: #{algorithm}",
        "set algorithm to #{TUTOR_WORD_COUNT_ALGORITHM} in #{TUTOR_WORD_RATCHET_PATH} and recount every chapter with that method"
      )
    end

    ceilings = payload['chapters']
    chapters.each do |relative|
      unless ceilings.key?(relative)
        add_error(
          "Untracked Tutor chapter missing from word-count ratchet: #{relative}",
          "add #{relative} to #{TUTOR_WORD_RATCHET_PATH} with its current word count as the ceiling"
        )
        next
      end

      ceiling = ceilings[relative]
      unless ceiling.is_a?(Integer) && ceiling >= 0
        add_error(
          "Tutor word-count ratchet ceiling must be a non-negative integer: #{relative}",
          "set #{relative} in #{TUTOR_WORD_RATCHET_PATH} to a non-negative integer word-count ceiling"
        )
        next
      end

      count = self.class.tutor_chapter_word_count(@source.join(relative).read)
      next if count <= ceiling

      add_error(
        "Tutor chapter exceeds word-count ratchet: #{relative} has #{count} words, ceiling #{ceiling}",
        "shorten #{relative} to #{ceiling} words or fewer, or intentionally raise the ceiling in #{TUTOR_WORD_RATCHET_PATH} and commit that baseline with the chapter"
      )
    end

    (ceilings.keys - chapters).sort.each do |relative|
      add_error(
        "Tutor word-count ratchet lists a missing chapter: #{relative}",
        "remove #{relative} from #{TUTOR_WORD_RATCHET_PATH} or restore the chapter file"
      )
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
    puts 'Site checks passed (including pagination, internal links, JavaScript syntax, unpublished RCG output, Cloudflare beacon, published tests, Tutor sitemap, core routes/nav, unused images, CSS sanity, icons, and Tutor chapter word-count ratchets).'
  else
    warn check.errors.join("\n")
    exit 1
  end
end
