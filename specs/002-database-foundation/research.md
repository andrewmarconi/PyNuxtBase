# Research: Database Foundation

**Feature**: 002-database-foundation
**Date**: 2026-01-02
**Purpose**: Technical research to support implementation planning

## Research Topics

### 1. Django ORM UUID Primary Keys with PostgreSQL

**Decision**: Use PostgreSQL's native `uuid` data type with Django's `UUIDField`

**Rationale**:
- PostgreSQL has a dedicated 128-bit `uuid` data type (more efficient than `text` or `varchar`)
- Django provides built-in `UUIDField` that maps to PostgreSQL's native UUID type
- UUIDs provide better security (no enumeration attacks) and support distributed systems
- Consistent with PyNuxtBase Constitution requirement for UUID primary keys

**Implementation**:
```python
from django.db import models
import uuid

class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    class Meta:
        abstract = True
```

**Alternatives Considered**:
- **Auto-increment integers**: More space-efficient (8 bytes vs 16 bytes) but exposes record counts, causes enumeration vulnerabilities, and creates merge conflicts in multi-developer scenarios
- **UUID v7**: Time-ordered for better B-tree index performance but leaks timestamp information
- **String-encoded UUIDs**: Human-readable but add overhead and less efficient

**Chosen**: UUID v4 (default in Django) - provides adequate randomness and security without information leakage

**Source**: PostgreSQL and UUID as primary key (Maciej Walkowiak), Django UUID Field documentation

---

### 2. Automatic Timestamp Management

**Decision**: Use Django's abstract base model with `auto_now_add` and `auto_now` for timestamps

**Rationale**:
- Django provides built-in support for automatic timestamp fields
- Abstract base class ensures consistency across all models
- `auto_now_add` sets timestamp on creation only (immutable)
- `auto_now` updates timestamp on every save (mutable)
- Follows industry best practices for audit trails

**Implementation**:
```python
from django.db import models

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ['-updated_at']
```

**Alternatives Considered**:
- **Custom save() method**: More control but requires overriding on every model
- **Django-model-utils package**: Third-party dependency with similar functionality
- **Database triggers**: Cross-database but harder to maintain and test

**Chosen**: Built-in Django `auto_now_add`/`auto_now` - simple, well-tested, no external dependencies

**Best Practices**:
- Use abstract base model pattern for reusability
- Define consistent field names (`created_at`, `updated_at`)
- Add ordering by `updated_at` for efficient queries
- Set timezone-aware datetimes (Django default: UTC)

**Source**: Django Best Practices - Part1 (Mshaeri), TimeStampedModel pattern (GeeksforGeeks)

---

### 3. Shared Database Connection (Django + Future FastAPI)

**Decision**: Configure Django ORM with connection pooling; FastAPI will use same database connection via separate pool

**Rationale**:
- Django and FastAPI operate in separate processes but access the same database
- Connection pooling is critical for performance (reduces connection overhead)
- Each framework needs its own connection pool configuration
- Database credentials shared via environment variables

**Implementation**:

**Django (Django ORM)**:
```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DB_NAME'),
        'USER': env('DB_USER'),
        'PASSWORD': env('DB_PASSWORD'),
        'HOST': env('DB_HOST'),
        'PORT': env('DB_PORT'),
        'OPTIONS': {
            'MAX_CONNS': 20,           # Maximum pool size
            'CONN_MAX_AGE': 600,         # Connection lifetime (10 minutes)
        },
    }
}
```

**FastAPI (Future Feature)**:
```python
# Will be configured in Feature 2.1
# Uses separate asyncpg connection pool
# Shares same DATABASE_URL environment variable
```

**Alternatives Considered**:
- **Single connection pool shared across frameworks**: Not possible due to async/sync incompatibility
- **Separate databases**: Breaks data consistency and adds complexity
- **No connection pooling**: Degraded performance, connection overhead

**Chosen**: Separate pools, shared credentials - maintains separation of concerns while accessing same data

**Connection Pool Settings**:
- **MAX_CONNS**: 20 (default, suitable for moderate traffic)
- **CONN_MAX_AGE**: 600 seconds (prevents stale connections)
- **Future scaling**: Can increase pool size based on metrics

**Source**: Database Connection Pooling in FastAPI (Medium), Django PostgreSQL settings

---

### 4. Migration Version Control Best Practices

**Decision**: Use Django's built-in migration system with Git for version control and conflict resolution

**Rationale**:
- Django migrations are the standard way to manage schema evolution
- Git provides version control for migration files
- Team collaboration requires clear workflow for conflict resolution
- Migration files are Python code, making conflicts resolvable

**Implementation**:
```python
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# View migration status
python manage.py showmigrations
```

**Team Workflow**:
1. **Before starting work**: `git pull` to get latest migrations
2. **After creating migrations**: Review migration file, commit with descriptive message
3. **Before pushing**: `git pull --rebase` to integrate others' migrations
4. **If conflict occurs**: Merge migration files, renumber if needed, test locally

**Conflict Resolution Strategies**:
- **Merge migration files**: Git merge both migrations, then create new merge migration
- **Use `--merge`**: `python manage.py makemigrations --merge` for divergent branches
- **Renumber migrations**: Use Django's `makemigrations --empty` if needed
- **Test thoroughly**: Always run `python manage.py migrate` after resolution

**Best Practices**:
- **One migration per logical change**: Keep migrations atomic and focused
- **Descriptive names**: Use meaningful migration names (e.g., `0002_add_user_model.py`)
- **Squash periodically**: Combine old migrations (after feature freeze)
- **Never edit applied migrations**: Only new migrations can be safely edited
- **Backup before major changes**: Use `python manage.py dumpdata` for safety

**Alternatives Considered**:
- **Manual SQL**: More control but loses Django ORM benefits, no rollback support
- **Alembic**: Powerful but doesn't integrate with Django ORM
- **No migrations**: High risk of data inconsistency in team environments

**Chosen**: Django migrations with Git - best integration with ORM, supports rollback, standard practice

**Source**: Mastering Django Migrations, Real-Life Workflow for Django Migrations, Django Forum discussions

---

### 5. Database Health Check Implementation

**Decision**: Implement Django management command for database health checks with connection pool monitoring

**Rationale**:
- Health checks are critical for monitoring and load balancing
- Django management commands provide standard interface
- Connection pool status indicates system health
- Supports future integration with FastAPI health endpoints

**Implementation**:
```python
# users/management/commands/db_health.py
from django.core.management.base import BaseCommand
from django.db import connections

class Command(BaseCommand):
    def handle(self, *args, **options):
        try:
            # Test database connection
            db_conn = connections['default']
            with db_conn.cursor() as cursor:
                cursor.execute('SELECT 1')
            
            # Check connection pool status
            pool = getattr(db_conn, 'pool', None)
            if pool:
                self.stdout.write(f"✅ Database connection: OK")
                self.stdout.write(f"   Pool size: {pool.max_conns}")
                self.stdout.write(f"   Active connections: {pool.num_used}")
            else:
                self.stdout.write("✅ Database connection: OK (no pool info)")
        except Exception as e:
            self.stderr.write(f"❌ Database connection: FAILED - {e}")
            raise
```

**Usage**:
```bash
python manage.py db_health
```

**Alternatives Considered**:
- **Django Health Check package**: Third-party dependency, may not expose pool details
- **Direct PostgreSQL query**: Bypasses Django, harder to maintain
- **No health check**: Reduces observability, harder to debug issues

**Chosen**: Django management command - standard interface, exposes connection pool info, no external dependencies

**Source**: Database Pooling in Django (Medium), Django Management Commands documentation

---

## Summary of Technical Decisions

| Decision | Technology | Key Benefits |
|-----------|------------|---------------|
| **UUID Primary Keys** | PostgreSQL `uuid` type + Django `UUIDField` | Security, distributed support, avoids enumeration |
| **Automatic Timestamps** | Django `auto_now_add`/`auto_now` + abstract base | Consistency, audit trails, no external deps |
| **Connection Pooling** | Django pool + FastAPI asyncpg pool (future) | Performance, connection reuse, scalable |
| **Migration System** | Django migrations + Git version control | Rollback support, team collaboration, standard workflow |
| **Health Checks** | Django management command | Observability, connection pool monitoring, standard interface |

## Unresolved Questions

None - all research topics have been resolved with concrete technical decisions.

## Next Steps

1. **Phase 1**: Create data-model.md with entity definitions based on research
2. **Phase 1**: Generate database contracts (OpenAPI-style schema)
3. **Phase 1**: Write quickstart.md with implementation guidance
4. **Phase 2**: Implement models, migrations, and health checks
