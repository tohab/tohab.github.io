# frozen_string_literal: true

# Run: bundle exec ruby tests/image_dimensions_test.rb
require 'fileutils'
require 'tmpdir'
require 'jekyll'
require_relative '../_plugins/image_dimensions'

def assert_equal(expected, actual, message)
  raise "#{message}\nexpected: #{expected.inspect}\n  actual: #{actual.inspect}" unless expected == actual
end

IMAGES = Jekyll::ImageDimensions

# Minimal headers: enough for the parser, not real pictures.
png = "\x89PNG\r\n\x1A\n".b + [13].pack('N') + 'IHDR' + [640, 480].pack('N2')
gif = 'GIF89a'.b + [32, 16].pack('v2')
webp = lambda { |kind, payload| 'RIFF'.b + [0].pack('V') + 'WEBP' + kind + [payload.bytesize].pack('V') + payload }
lossy = webp.call('VP8 ', "\0\0\0\x9D\x01\x2A".b + [800, 1000].pack('v2'))
lossless = webp.call('VP8L', "\x2F".b + [(1400 - 1) | ((900 - 1) << 14)].pack('V'))
extended = webp.call('VP8X', "\0\0\0\0".b + [299, 0, 199, 0].pack('vCvC'))
frame = "\xFF\xC0".b + [11, 8, 300, 400].pack('nCnn') + "\x01\x01\x11\x00".b # 400 wide, 300 high
exif = lambda do |order, orientation|
  short, long = order == 'II' ? %w[v V] : %w[n N]
  tiff = order.b + [42].pack(short) + [8].pack(long) + [1].pack(short) + [0x0112, 3].pack("#{short}2") + [1].pack(long) + [orientation, 0].pack("#{short}2")
  body = "Exif\0\0".b + tiff
  "\xFF\xE1".b + [body.bytesize + 2].pack('n') + body
end
svg = ->(attributes) { %(<?xml version="1.0"?>\n<svg xmlns="x" #{attributes}><rect width="5" height="5"/></svg>) }

Dir.mktmpdir('image-dimensions') do |root|
  {
    'photo.png' => [png, [640, 480]],
    'anim.gif' => [gif, [32, 16]],
    'lossy.webp' => [lossy, [800, 1000]],
    'lossless.webp' => [lossless, [1400, 900]],
    'extended.webp' => [extended, [300, 200]],
    'plain.jpg' => ["\xFF\xD8".b + frame, [400, 300]],
    'upright.jpg' => ["\xFF\xD8".b + exif.call('II', 1) + frame, [400, 300]],
    'sideways.jpg' => ["\xFF\xD8".b + exif.call('II', 6) + frame, [300, 400]],
    'sideways-be.jpg' => ["\xFF\xD8".b + exif.call('MM', 8) + frame, [300, 400]],
    'pixels.svg' => [svg.call('viewBox="0 0 1 1" width="112" height="268"'), [112.0, 268.0]],
    'print.svg' => [svg.call('width="1in" height="72pt"'), [96.0, 96.0]],
    'fluid.svg' => [svg.call('width="100%" height="100%" viewBox="0 0 10 10"'), nil],
    'broken.png' => ['not an image', nil],
    'truncated.jpg' => ["\xFF\xD8\xFF".b, nil]
  }.each do |name, (bytes, size)|
    File.binwrite(File.join(root, name), bytes)
    assert_equal(size, IMAGES.measure(File.join(root, name)), "Size of #{name}")
  end

  FileUtils.mkdir_p(File.join(root, 'blog/post'))
  File.binwrite(File.join(root, 'a b.png'), png)
  File.binwrite(File.join(File.dirname(root), "outside-#{File.basename(root)}.png"), png)
  resolver = IMAGES::Resolver.new(root, baseurl: '/base', url: 'https://example.org')
  page = File.join(root, 'blog/post')
  {
    '/photo.png' => [640, 480],
    '/base/photo.png?abc123' => [640, 480],
    '/a%20b.png' => [640, 480],
    '../../photo.png' => [640, 480],
    'https://example.org/base/photo.png' => [640, 480],
    'https://elsewhere.org/photo.png' => nil,
    '//elsewhere.org/photo.png' => nil,
    'data:image/png;base64,AAAA' => nil,
    '/missing.png' => nil,
    "/../outside-#{File.basename(root)}.png" => nil,
    '' => nil
  }.each { |src, size| assert_equal(size, resolver.size(src, page), "Lookup of #{src.inspect}") }
  File.delete(File.join(File.dirname(root), "outside-#{File.basename(root)}.png"))
end

rewrite = ->(html, **options) { IMAGES.rewrite(html, **options) { |src| src.include?('none') ? nil : [400, 300] } }
sized = 'width="400" height="300" style="--img-ratio:1.3333"'
{
  '<img src="a.png" alt="">' => %(<img src="a.png" alt="" #{sized}>),
  '<img src="a.png" alt="" />' => %(<img src="a.png" alt="" #{sized}/>),
  '<img src="a.png" alt="1 > 0">' => %(<img src="a.png" alt="1 > 0" #{sized}>),
  '<img src="a.png" style="opacity: 0.5">' => '<img src="a.png" style="--img-ratio:1.3333;opacity: 0.5" width="400" height="300">'
}.each { |before, after| assert_equal(after, rewrite.call(before), 'Missing dimensions must be added') }

[
  '<img src="a.png" width="10" height="20">',
  '<img src="a.png" width="100%" height="auto">',
  '<img src="a.png" width="50">',
  '<img src="none.png">',
  '<img class="emoji" src="a.png">',
  '<!-- <img src="a.png"> -->',
  '<script>const html = \'<img src="a.png">\';</script>',
  '<pre><code><img src="a.png"></code></pre>'
].each { |html| assert_equal(html, rewrite.call(html), 'Tag must be left alone') }

post = '<img src="none.png"><div class="post-content"><img src="none1"><img src="none2"><img src="none3" loading="eager"></div>'
assert_equal(post, rewrite.call(post), 'Only posts get lazy loading')
assert_equal(
  post.sub('<img src="none2">', '<img src="none2" loading="lazy" decoding="async">'),
  rewrite.call(post, lazy: true),
  'Post images after the first must load lazily'
)

once = rewrite.call('<div class="post-content"><img src="a"><img src="b"></div>', lazy: true)
assert_equal(once, rewrite.call(once, lazy: true), 'A second pass must change nothing')

puts 'Image dimension tests passed (PNG, GIF, WebP, JPEG orientation, SVG, URL lookup, untouched tags, lazy loading).'
