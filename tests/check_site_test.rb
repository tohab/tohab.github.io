# frozen_string_literal: true

require 'fileutils'
require 'json'
require 'tmpdir'
require 'jekyll'
require_relative '../scripts/check_site'
require_relative '../_plugins/validate_output'
require_relative '../_plugins/auto_description'

# Exercise the failure cases as well as the happy path without network requests.
def assert(condition, message)
  raise message unless condition
end

item_class = Struct.new(:path, :target) do
  def destination(_destination)
    target
  end
end
site_class = Struct.new(:dest, :items) do
  def each_site_file(&block)
    items.each(&block)
  end
end
site = site_class.new('/output', [item_class.new('one.md', '/output/work/index.html')])
Jekyll::OutputGuard.validate!(site)
site.items << item_class.new('two.md', '/output/work/index.html')
begin
  Jekyll::OutputGuard.validate!(site)
  raise 'Duplicate output must fail'
rescue Jekyll::Errors::FatalException => e
  assert(e.message.include?('one.md') && e.message.include?('two.md'), 'Collision must identify both sources')
end

converter = Object.new
def converter.convert(markdown)
  Kramdown::Document.new(markdown).to_html
end
description_site = Struct.new(:converter) do
  def find_converter_instance(_type)
    converter
  end
end.new(converter)
post = Struct.new(:site, :content, :data).new(description_site, 'First sentence. Second sentence.', { 'description' => 'Author supplied summary' })
Jekyll::AutoDescription.update(post)
assert(post.data['description'] == 'Author supplied summary', 'Custom plugin must preserve authored summaries')
post.data['description'] = nil
Jekyll::AutoDescription.update(post)
assert(post.data['description'] == 'First sentence.', 'Custom plugin must generate a missing summary')

BEACON = '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "test"}\'></script>'
NAV = <<~HTML.freeze
  <nav id="navbar">
    <a href="/blog/">blog</a>
    <a href="/music/">music</a>
    <a href="/work/">work</a>
    <a href="/etc/">etc.</a>
    <a href="/etc/tutor/">tutor</a>
  </nav>
HTML
MAIN_CSS = <<~CSS.freeze
  .fa-solid::before{content:""}.fa-tag::before{width:1em}
  @media (max-width:767.98px){.navbar-nav{display:block}}
  @media (max-width:860px){.home-hero{grid-template-columns:1fr}}
  @media (max-width:640px){.home{padding:0}}
CSS

def page_html(body = 'content', beacon: BEACON, title: 'ok', nav: NAV)
  "<html><head><title>#{title}</title></head><body>#{nav}<div role=\"main\">#{body}<img src=\"/assets/img/home/banner.png\" alt=\"\"></div>#{beacon}</body></html>"
end

Dir.mktmpdir('site-check') do |root|
  source = File.join(root, 'source')
  output = File.join(root, 'output')
  FileUtils.mkdir_p(File.join(source, '_pages'))
  File.write(File.join(source, '_pages/blog.md'), "---\npagination:\n  per_page: 1\n---\n")
  %w[
    index.html blog/index.html blog/page/2/index.html music/index.html work/index.html
    etc/index.html etc/tutor/index.html etc/games/index.html etc/films/index.html
    resume/index.html secret/index.html tree/index.html tutor/index.html feed.xml sitemap.xml
  ].each do |path|
    FileUtils.mkdir_p(File.dirname(File.join(output, path)))
    File.write(File.join(output, path), page_html)
  end
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')
  File.write(File.join(output, 'blog/index.html'), page_html('<ul class="post-list"><li>post</li></ul><a href="/blog/page/2/">next</a>'))
  FileUtils.mkdir_p(File.join(output, 'meet'))
  File.write(File.join(output, 'meet/index.html'), '<html><meta http-equiv="refresh" content="0; url=https://cal.com/example"></html>')
  File.write(File.join(output, 'tutor/index.html'), '<html><meta http-equiv="refresh" content="0; url=/etc/tutor/"></html>')
  FileUtils.mkdir_p(File.join(output, 'assets/css'))
  FileUtils.mkdir_p(File.join(output, 'assets/img/home'))
  File.write(File.join(output, 'assets/css/main.css'), MAIN_CSS)
  File.write(File.join(output, 'assets/img/home/sapiens-first-mark.png'), 'png')
  File.write(File.join(output, 'assets/img/home/banner.png'), 'png')
  check = -> { SiteCheck.new(output, source: source) }
  result = check.call
  assert(result.run, "Valid site should pass: #{result.errors.join('; ')}")

  File.write(File.join(output, 'index.html'), page_html('<a href="/missing/">broken</a>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing internal target /missing/') }, 'Missing internal target must fail')

  File.write(File.join(output, 'index.html'), page_html('<a href="https://site.invalid/missing/">absolute internal link</a>'))
  assert(!check.call.run, 'Absolute same-host links must also be checked')
  File.write(File.join(output, 'index.html'), page_html('<a href="https://external.invalid/unavailable/">external</a>'))
  assert(check.call.run, 'External requests must not be part of offline release checks')

  File.write(File.join(output, 'index.html'), page_html('<script src="/missing.js"></script>'))
  assert(!check.call.run, 'Missing JavaScript asset must fail')
  File.write(File.join(output, 'index.html'), page_html('<script>const = ;</script>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Inline JavaScript') }, 'Invalid JavaScript must fail')
  File.write(File.join(output, 'index.html'), page_html('<script>const answer = 42;</script>'))
  assert(check.call.run, 'Valid JavaScript should pass')

  File.write(File.join(output, 'sitemap.xml'), '<urlset><url><loc>https://site.invalid/rcg/</loc></url></urlset>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('RCG must stay out of the sitemap') && error.include?('fix:') }, 'RCG in the sitemap must fail')
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')
  FileUtils.mkdir_p(File.join(output, 'rcg'))
  File.write(File.join(output, 'rcg/index.html'), '<html></html>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Unpublished RCG output') }, 'Published RCG pages must fail')
  FileUtils.rm_r(File.join(output, 'rcg'))
  FileUtils.mkdir_p(File.join(output, 'rcg-apply'))
  File.write(File.join(output, 'rcg-apply/index.html'), '<html></html>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Unpublished RCG output') }, 'Published RCG apply page must fail')
  FileUtils.rm_r(File.join(output, 'rcg-apply'))
  FileUtils.mkdir_p(File.join(output, 'assets/rcg/room'))
  File.write(File.join(output, 'assets/rcg/preview.html'), '<html></html>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Unpublished RCG output') }, 'Published RCG assets must fail')
  FileUtils.rm_r(File.join(output, 'assets/rcg'))
  FileUtils.mkdir_p(File.join(output, 'secret_plain'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('secret_plain') }, 'Private draft directory must fail')
  FileUtils.rm_r(File.join(output, 'secret_plain'))

  File.write(File.join(output, 'blog/index.html'), page_html('<ul class="post-list"></ul>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('posts per page') }, 'Disabled pagination must fail')
  File.write(File.join(output, 'blog/index.html'), page_html('<ul class="post-list"><li>post</li></ul><a href="/blog/page/2/">next</a>'))

  File.write(File.join(output, 'index.html'), page_html('content', beacon: ''))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing Cloudflare beacon') }, 'Missing Cloudflare beacon must fail')
  File.write(File.join(output, 'index.html'), page_html)
  assert(check.call.run, 'Redirect stubs may omit the Cloudflare beacon')

  FileUtils.mkdir_p(File.join(output, 'etc/tutor/flashcards/tests'))
  File.write(File.join(output, 'etc/tutor/flashcards/tests/flashcards.test.mjs'), 'export {}')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Published') }, 'Published flashcards tests must fail')
  FileUtils.rm_r(File.join(output, 'etc/tutor/flashcards/tests'))
  assert(check.call.run, 'Site should pass after removing published tests')

  File.write(File.join(output, 'sitemap.xml'), '<urlset><url><loc>https://site.invalid/tutor/</loc></url></urlset>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Legacy Tutor redirect') }, 'Legacy Tutor redirects in the sitemap must fail')
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')
  assert(check.call.run, 'Site should pass after removing legacy Tutor sitemap URLs')

  File.write(File.join(output, 'index.html'), page_html('<a href="/missing/">broken</a>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing internal target /missing/') }, 'Broken internal link variant must fail')
  File.write(File.join(output, 'index.html'), page_html)

  File.write(File.join(output, 'music/index.html'), page_html('content', beacon: ''))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing Cloudflare beacon: music/index.html') }, 'Missing beacon variant must fail')
  File.write(File.join(output, 'music/index.html'), page_html)

  File.write(File.join(output, 'sitemap.xml'), '<urlset><url><loc>https://site.invalid/tutor/</loc></url></urlset>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Legacy Tutor redirect') }, 'Legacy sitemap URL variant must fail')
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')

  File.write(File.join(output, 'assets/img/home/orphan.png'), 'png')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Unreferenced image: assets/img/home/orphan.png') }, 'Unreferenced image variant must fail')
  File.delete(File.join(output, 'assets/img/home/orphan.png'))
  assert(check.call.run, 'Allowlisted unused homepage mark must not fail the unused-image check')

  File.write(File.join(output, 'index.html'), page_html('content', title: ''))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Empty title on /') }, 'Empty title must fail')
  File.write(File.join(output, 'index.html'), page_html)

  File.write(File.join(output, 'work/index.html'), page_html('content', nav: '<nav id="navbar"><a href="/blog/">blog</a></nav>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing nav link /music/ on /work/') }, 'Broken nav variant must fail')
  File.write(File.join(output, 'work/index.html'), page_html)

  File.write(File.join(output, 'index.html'), page_html('<img src="/assets/img/prof_pic.png" alt="">'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Legacy deleted asset referenced') }, 'Legacy deleted PNG reference must fail')
  File.write(File.join(output, 'index.html'), page_html)

  File.write(File.join(output, 'index.html'), page_html('<i class="fa-solid fa-tag"></i>'))
  assert(check.call.run, 'An icon with a style must pass')
  File.write(File.join(output, 'index.html'), page_html('<i class="fa-solid fa-tags"></i>'))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Icon has no style: fa-tags (from /)') && error.include?('fix:') }, 'An icon without a style must fail')
  File.write(File.join(output, 'index.html'), page_html)

  FileUtils.mkdir_p(File.join(output, 'assets/js'))
  File.write(File.join(output, 'assets/js/icons.js'), %q(document.body.innerHTML = '<i class="ti ti-search"></i>';))
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Icon has no style: ti-search (from /assets/js/icons.js)') }, 'An icon added by a script must have a style')
  FileUtils.rm_r(File.join(output, 'assets/js'))

  FileUtils.mkdir_p(File.join(output, 'assets/webfonts'))
  File.write(File.join(output, 'assets/webfonts/fa-solid-900.woff2'), 'font')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Icon font in output: assets/webfonts/fa-solid-900.woff2') }, 'Icon fonts must not ship')
  FileUtils.rm_r(File.join(output, 'assets/webfonts'))

  FileUtils.mkdir_p(File.join(output, 'tutor/assets'))
  File.write(File.join(output, 'tutor/assets/tutor.css'), 'body{}')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Legacy Tutor asset copied') }, 'Copied legacy Tutor assets must fail')
  FileUtils.rm_r(File.join(output, 'tutor/assets'))
  assert(check.call.run, 'Site should pass after restoring the valid fixture')
end

def write_tutor_ratchet_fixture(source, chapters)
  FileUtils.mkdir_p(File.join(source, 'scripts'))
  chapters.each do |relative, body|
    path = File.join(source, relative)
    FileUtils.mkdir_p(File.dirname(path))
    File.write(path, body)
  end
  ceilings = chapters.transform_values { |body| SiteCheck.tutor_chapter_word_count(body) }
  File.write(
    File.join(source, 'scripts/tutor_word_ratchets.json'),
    JSON.pretty_generate(
      'algorithm' => SiteCheck::TUTOR_WORD_COUNT_ALGORITHM,
      'chapters' => ceilings
    ) + "\n"
  )
  ceilings
end

Dir.mktmpdir('tutor-word-ratchet') do |root|
  source = File.join(root, 'source')
  output = File.join(root, 'output')
  FileUtils.mkdir_p(File.join(source, '_pages'))
  File.write(File.join(source, '_pages/blog.md'), "---\npagination:\n  per_page: 1\n---\n")
  %w[
    index.html blog/index.html blog/page/2/index.html music/index.html work/index.html
    etc/index.html etc/tutor/index.html etc/games/index.html etc/films/index.html
    resume/index.html secret/index.html tree/index.html tutor/index.html feed.xml sitemap.xml
  ].each do |path|
    FileUtils.mkdir_p(File.dirname(File.join(output, path)))
    File.write(File.join(output, path), page_html)
  end
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')
  File.write(File.join(output, 'blog/index.html'), page_html('<ul class="post-list"><li>post</li></ul><a href="/blog/page/2/">next</a>'))
  FileUtils.mkdir_p(File.join(output, 'meet'))
  File.write(File.join(output, 'meet/index.html'), '<html><meta http-equiv="refresh" content="0; url=https://cal.com/example"></html>')
  File.write(File.join(output, 'tutor/index.html'), '<html><meta http-equiv="refresh" content="0; url=/etc/tutor/"></html>')
  FileUtils.mkdir_p(File.join(output, 'assets/css'))
  FileUtils.mkdir_p(File.join(output, 'assets/img/home'))
  File.write(File.join(output, 'assets/css/main.css'), MAIN_CSS)
  File.write(File.join(output, 'assets/img/home/sapiens-first-mark.png'), 'png')
  File.write(File.join(output, 'assets/img/home/banner.png'), 'png')

  chapter_path = 'tutor_src/content/xaphoon/chapters/01-left-hand.md'
  chapter_body = "---\nid: chapter-1\ntitle: Left Hand\n---\n\nSeal the open holes and keep hole 1 down.\n"
  write_tutor_ratchet_fixture(source, chapter_path => chapter_body)
  check = -> { SiteCheck.new(output, source: source) }
  result = check.call
  assert(result.run, "Tutor chapters at the committed baseline should pass: #{result.errors.join('; ')}")

  File.write(File.join(source, chapter_path), chapter_body.sub('open holes', 'holes'))
  result = check.call
  assert(result.run, "Tutor chapters below the committed baseline should pass: #{result.errors.join('; ')}")
  File.write(File.join(source, chapter_path), chapter_body)

  File.write(File.join(source, chapter_path), chapter_body + "Extra padding words must fail the ratchet.\n")
  result = check.call
  assert(!result.run, 'Tutor chapter exceeding its baseline must fail')
  exceed = result.errors.find { |error| error.include?('Tutor chapter exceeds word-count ratchet') }
  assert(exceed, 'Exceeding a Tutor baseline must name the ratchet failure')
  assert(exceed.include?(chapter_path), 'Exceeding a Tutor baseline must name the chapter path')
  assert(exceed.include?('fix:'), 'Exceeding a Tutor baseline must include a fix: self-correction')
  assert(exceed.include?('scripts/tutor_word_ratchets.json'), 'Exceeding a Tutor baseline must say how to update the committed ceiling')
  File.write(File.join(source, chapter_path), chapter_body)
  assert(check.call.run, 'Tutor ratchet fixture should pass after restoring the chapter')

  new_chapter = 'tutor_src/content/meditation/chapters/01-meet-your-breath.md'
  FileUtils.mkdir_p(File.dirname(File.join(source, new_chapter)))
  File.write(File.join(source, new_chapter), "---\nid: chapter-1\n---\n\nMeet the breath before you try to control it.\n")
  result = check.call
  assert(!result.run, 'A new Tutor chapter missing from the baseline must fail')
  missing = result.errors.find { |error| error.include?('Untracked Tutor chapter missing from word-count ratchet') }
  assert(missing, 'Untracked Tutor chapters must be flagged')
  assert(missing.include?(new_chapter), 'Untracked Tutor chapter errors must name the new file')
  assert(missing.include?('fix:'), 'Untracked Tutor chapter errors must include a fix: self-correction')
end

puts 'Build tests passed (duplicate outputs, authored/generated summaries, valid output, links/assets, JavaScript, unpublished RCG output, RCG sitemap exclusion, private files, pagination, Cloudflare beacon, published tests, Tutor sitemap, core routes/nav, unused images, CSS sanity, icons, Tutor chapter word-count ratchets, and broken-variant coverage).'
