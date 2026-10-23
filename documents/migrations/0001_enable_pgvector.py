"""
Turns on the pgvector extension inside PostgreSQL (like installing a plug-in).
It must run BEFORE the Chunk table is created, because that table has a vector column.
"""
from django.db import migrations
from pgvector.django import VectorExtension


class Migration(migrations.Migration):
    dependencies = []
    operations = [VectorExtension()]
