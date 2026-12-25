# frozen_string_literal: true

require 'fileutils'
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

Dir.mktmpdir('site-check') do |root|
  source = File.join(root, 'source')
  output = File.join(root, 'output')
  FileUtils.mkdir_p(File.join(source, '_pages'))
  File.write(File.join(source, '_pages/blog.md'), "---\npagination:\n  per_page: 1\n---\n")
  beacon = '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "test"}\'></script>'
  %w[
    index.html blog/index.html blog/page/2/index.html music/index.html work/index.html
    etc/index.html etc/tutor/index.html etc/games/index.html etc/films/index.html
    resume/index.html secret/index.html feed.xml sitemap.xml
  ].each do |path|
    FileUtils.mkdir_p(File.dirname(File.join(output, path)))
    File.write(File.join(output, path), "<html>#{beacon}</html>")
  end
  File.write(File.join(output, 'sitemap.xml'), '<urlset></urlset>')
  File.write(File.join(output, 'blog/index.html'), "<ul class=\"post-list\"><li>post</li></ul><a href=\"/blog/page/2/\">next</a>#{beacon}")
  FileUtils.mkdir_p(File.join(output, 'meet'))
  File.write(File.join(output, 'meet/index.html'), '<html><meta http-equiv="refresh" content="0; url=https://cal.com/example"></html>')
  FileUtils.mkdir_p(File.join(output, 'tutor'))
  File.write(File.join(output, 'tutor/index.html'), '<html><meta http-equiv="refresh" content="0; url=/etc/tutor/"></html>')
  check = -> { SiteCheck.new(output, source: source) }
  assert(check.call.run, 'Valid site should pass')

  File.write(File.join(output, 'index.html'), "<a href=\"/missing/\">broken</a>#{beacon}")
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing internal target /missing/') }, 'Missing internal target must fail')

  File.write(File.join(output, 'index.html'), "<a href=\"https://site.invalid/missing/\">absolute internal link</a>#{beacon}")
  assert(!check.call.run, 'Absolute same-host links must also be checked')
  File.write(File.join(output, 'index.html'), "<a href=\"https://external.invalid/unavailable/\">external</a>#{beacon}")
  assert(check.call.run, 'External requests must not be part of offline release checks')

  File.write(File.join(output, 'index.html'), "<script src=\"/missing.js\"></script>#{beacon}")
  assert(!check.call.run, 'Missing JavaScript asset must fail')
  File.write(File.join(output, 'index.html'), "<script>const = ;</script>#{beacon}")
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Inline JavaScript') }, 'Invalid JavaScript must fail')
  File.write(File.join(output, 'index.html'), "<script>const answer = 42;</script>#{beacon}")
  assert(check.call.run, 'Valid JavaScript should pass')

  File.write(File.join(output, 'sitemap.xml'), '<urlset><url><loc>https://site.invalid/rcg/</loc></url></urlset>')
  result = check.call
  assert(!result.run && result.errors.include?('RCG must stay out of the sitemap'), 'RCG in the sitemap must fail')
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

  File.write(File.join(output, 'blog/index.html'), "<ul class=\"post-list\"></ul>#{beacon}")
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('posts per page') }, 'Disabled pagination must fail')
  File.write(File.join(output, 'blog/index.html'), "<ul class=\"post-list\"><li>post</li></ul><a href=\"/blog/page/2/\">next</a>#{beacon}")

  File.write(File.join(output, 'index.html'), '<html></html>')
  result = check.call
  assert(!result.run && result.errors.any? { |error| error.include?('Missing Cloudflare beacon') }, 'Missing Cloudflare beacon must fail')
  File.write(File.join(output, 'index.html'), "<html>#{beacon}</html>")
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
end

puts 'Build tests passed (duplicate outputs, authored/generated summaries, valid output, links/assets, JavaScript, unpublished RCG output, RCG sitemap exclusion, private files, pagination, Cloudflare beacon, published tests, Tutor sitemap).'
