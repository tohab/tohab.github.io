#!/usr/bin/env ruby
# frozen_string_literal: true

# Keeps blog tags to the list in _data/tags.yml.

require 'date'
require 'pathname'
require 'yaml'

class TagCheck
  TAGS_PATH = '_data/tags.yml'
  FRONT_MATTER = /\A---\s*\n(.*?)\n---\s*\n/m

  attr_reader :errors

  def initialize(source = File.expand_path('..', __dir__))
    @source = Pathname.new(source)
    @errors = []
  end

  def run
    config = YAML.safe_load(@source.join(TAGS_PATH).read) || {}
    allowed = config['allowed'] || []
    retired = config['retired'] || {}
    check_config(allowed, retired)

    used = []
    posts.each do |path, tags|
      used |= tags
      add_error("Repeated tag in #{path}", 'list each tag once') if tags.uniq.length < tags.length
      (tags - allowed).each { |tag| add_error("#{retired.key?(tag) ? 'Retired' : 'Unknown'} tag \"#{tag}\" in #{path}", hint(tag, retired)) }
    end
    (allowed - used).each do |tag|
      add_error("Tag \"#{tag}\" has no published posts", "remove it from `allowed` in #{TAGS_PATH}, and add it to `retired` if its page was ever public")
    end
    errors.empty?
  end

  private

  def posts
    @source.glob('_posts/**/*.{md,markdown}').sort.filter_map do |path|
      match = FRONT_MATTER.match(path.read(encoding: 'UTF-8')) or next
      data = YAML.safe_load(match[1], permitted_classes: [Date, Time], aliases: true) || {}
      next if data['published'] == false

      [path.relative_path_from(@source).to_s, Array(data['tags']).map { |tag| tag.to_s.strip }]
    end
  end

  def check_config(allowed, retired)
    (allowed & retired.keys).each { |tag| add_error("Tag \"#{tag}\" is both allowed and retired", "keep it in one list in #{TAGS_PATH}") }
    retired.each do |tag, replacement|
      next if replacement.nil? || allowed.include?(replacement)

      add_error("Retired tag \"#{tag}\" points to \"#{replacement}\", which isn't allowed", "point it to an allowed tag in #{TAGS_PATH}, or null")
    end
  end

  def hint(tag, retired)
    return "use a tag from `allowed` in #{TAGS_PATH}, or add this one there if several posts need it" unless retired.key?(tag)

    retired[tag] ? "use \"#{retired[tag]}\" instead" : "remove it, or use another tag from #{TAGS_PATH}"
  end

  def add_error(message, fix)
    errors << "#{message} fix: #{fix}"
  end
end

if $PROGRAM_NAME == __FILE__
  check = TagCheck.new(*ARGV.first(1))
  if check.run
    puts 'Tag checks passed.'
  else
    warn check.errors.join("\n")
    exit 1
  end
end
