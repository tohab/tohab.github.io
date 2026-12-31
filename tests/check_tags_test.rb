# frozen_string_literal: true

require 'fileutils'
require 'tmpdir'
require_relative '../scripts/check_tags'

def assert(condition, message)
  raise message unless condition
end

# Runs the check on a throwaway site and returns its errors.
def errors_for(posts, allowed: %w[travel music], retired: { 'trips' => 'travel', 'misc' => nil })
  Dir.mktmpdir('tag-check') do |root|
    FileUtils.mkdir_p([File.join(root, '_data'), File.join(root, '_posts')])
    File.write(File.join(root, '_data/tags.yml'), YAML.dump('allowed' => allowed, 'retired' => retired))
    posts.each_with_index do |front_matter, index|
      File.write(File.join(root, "_posts/2026-01-0#{index + 1}-post.md"), "#{YAML.dump(front_matter)}---\nText\n")
    end
    check = TagCheck.new(root)
    passed = check.run
    assert(passed == check.errors.empty?, 'run must report whether there were errors')
    check.errors
  end
end

both = { 'tags' => %w[travel music] }
assert(errors_for([both]).empty?, 'Allowed tags must pass')
assert(errors_for([both, { 'tags' => [] }, { 'tags' => nil }]).empty?, 'Posts without tags must pass')

errors = errors_for([both, { 'tags' => ['trips'] }])
assert(errors.length == 1 && errors.first.include?('Retired tag "trips"') && errors.first.include?('fix: use "travel" instead'), 'A retired tag must fail and name its replacement')

errors = errors_for([both, { 'tags' => ['misc'] }])
assert(errors.length == 1 && errors.first.include?('fix: remove it'), 'A dropped tag must fail')

errors = errors_for([both, { 'tags' => ['cooking'] }])
assert(errors.length == 1 && errors.first.include?('Unknown tag "cooking" in _posts/2026-01-02-post.md') && errors.first.include?('fix:'), 'An unknown tag must fail and name the post')

errors = errors_for([{ 'tags' => ['travel'] }])
assert(errors.length == 1 && errors.first.include?('Tag "music" has no published posts') && errors.first.include?('fix:'), 'An unused allowed tag must fail')

errors = errors_for([{ 'tags' => ['travel'] }, { 'published' => false, 'tags' => %w[music cooking] }])
assert(errors.length == 1 && errors.first.include?('music'), 'Unpublished posts must be ignored')

assert(errors_for([{ 'tags' => %w[travel travel music] }]).any? { |error| error.include?('Repeated tag') }, 'A repeated tag must fail')
assert(errors_for([both], retired: { 'trips' => 'holidays' }).any? { |error| error.include?("isn't allowed") }, 'A redirect to an unknown tag must fail')
assert(errors_for([both], retired: { 'music' => 'travel' }).any? { |error| error.include?('both allowed and retired') }, 'A tag in both lists must fail')

puts 'Tag check tests passed.'
