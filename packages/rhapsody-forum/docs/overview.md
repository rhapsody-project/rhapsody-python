# Rhapsody Forum Overview

Rhapsody Forum provides a framework-agnostic set of interfaces and schemas for
building forum systems. It mirrors the PHP ForumBundle concepts while leaving
storage, web framework, and UI concerns to concrete implementations.

## Core Concepts

- Forum: A social context containing categories and topics.
- Category: A grouping of topics within a forum.
- Topic: A thread of discussion with a root post and replies.
- Post: A single message in a topic.
- Poll: Optional structured voting attached to a topic.
- PostRevision: Audit trail for edits to posts.
- Search: Simple query container.

## Events

The package exposes event names equivalent to the PHP bundle:

- rhapsody.forum.event.topic.new
- rhapsody.forum.event.post.edited
- rhapsody.forum.event.topic.reply
- rhapsody.forum.event.topic.view

## Extension Points

- Repository interfaces for forums, categories, topics, posts, and polls.
- Manager services for common operations (update counts, view tracking).
- Schemas for validation and serialization.
