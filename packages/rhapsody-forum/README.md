# Rhapsody Forum

A Python library providing abstract forum functionality that can be extended by other projects. This library was converted from the original PHP Symfony bundle and provides the foundation for building forum systems.

See `docs/overview.md` and `docs/usage.md` for implementation guidance.

## Features

- **Abstract Models**: Base classes that define forum, category, topic, post, poll, and revision structure
- **Pydantic Schemas**: Request/response validation schemas
- **Repository Interfaces**: Abstract data access contracts mirroring the PHP bundle
- **Service Managers**: Base managers for common forum operations
- **Event Types**: Constants and event payloads matching the PHP events
- **FastAPI Templates**: Controller stubs for API endpoints

## Architecture

The library provides abstract components that can be extended:

```
rhapsody_forum/
├── models/          # Abstract base models
├── schemas/         # Pydantic validation schemas
├── services/        # Base service managers
├── repositories/    # Abstract repository interfaces
├── controllers/     # FastAPI controller templates
└── events.py        # Event constants + payloads
```

## License

MIT License - see LICENSE file for details.
