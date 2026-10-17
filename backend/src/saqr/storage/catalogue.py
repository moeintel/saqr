"""Shared, versioned category metadata and recorded raster artwork."""
from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
from saqr.storage.database import utc_now, read_json, json_text


class Catalogue:
    def __init__(self, database):
        self.database = database

    def categories(self, *, active_only=False):
        return self.database.fetch_all("""SELECT c.*,CASE WHEN a.local_path LIKE '/src/%' THEN a.local_path ELSE '/api/catalogue-assets/' || a.id END AS artwork_url,
            (SELECT COUNT(*) FROM cases WHERE category_id=c.id) AS usage_count
            FROM categories c LEFT JOIN catalogue_assets a ON a.id=c.artwork_asset_id
            """ + ("WHERE c.archived_at IS NULL " if active_only else "") + "ORDER BY sort_order,name,id")

    def names(self):
        return [c['name'] for c in self.categories(active_only=True)]

    def resolve_name(self, name):
        key=name.strip().casefold()
        matches=[c for c in self.categories(active_only=True) if key in {c['name'].casefold(),*(alias.casefold() for alias in read_json(c['aliases_json'],[]))}]
        return matches[0]['name'] if len(matches)==1 else None

    def save(self, values, category_id=None):
        values = dict(values)
        name = values['name'].strip()
        if not name:
            raise ValueError('A category name is required')
        with self.database.transaction() as conn:
            old = conn.execute('SELECT * FROM categories WHERE id=?', (category_id,)).fetchone() if category_id else None
            if category_id and not old:
                raise KeyError('Category not found')
            if old and old['version'] != values['expected_version']:
                raise ValueError('This category changed. Refresh before saving your edits.')
            if conn.execute('SELECT id FROM categories WHERE name=? COLLATE NOCASE AND id!=?', (name, category_id or '')).fetchone():
                raise ValueError('A category with this name already exists')
            for other in conn.execute('SELECT id,name,aliases_json FROM categories WHERE id!=?', (category_id or '',)):
                if name.casefold() in {other['name'].casefold(),*(alias.casefold() for alias in read_json(other['aliases_json'],[]))}:
                    raise ValueError('This name is already retained by another category')
            asset = values.get('artwork_asset_id')
            if asset and not conn.execute('SELECT id FROM catalogue_assets WHERE id=? AND case_id IS NULL', (asset,)).fetchone():
                raise ValueError('Choose a recorded artwork asset')
            category_id = category_id or 'cat_' + uuid4().hex[:16]
            fields = (name, values['description'].strip(), asset, values['accent'], values['sort_order'], utc_now() if values['archived'] else None)
            if old:
                aliases=read_json(old['aliases_json'],[])
                if old['name'] != name and old['name'] not in aliases:
                    aliases.append(old['name'])
                conn.execute('UPDATE categories SET name=?,description=?,artwork_asset_id=?,accent=?,sort_order=?,archived_at=?,aliases_json=?,version=version+1 WHERE id=?', (*fields,json_text(aliases), category_id))
            else:
                conn.execute('INSERT INTO categories(name,description,artwork_asset_id,accent,sort_order,archived_at,id) VALUES (?,?,?,?,?,?,?)', (*fields, category_id))
        return next(c for c in self.categories() if c['id'] == category_id)

    def remove(self, category_id, expected_version):
        with self.database.transaction() as conn:
            old = conn.execute('SELECT * FROM categories WHERE id=?', (category_id,)).fetchone()
            if not old:
                raise KeyError('Category not found')
            if old['version'] != expected_version:
                raise ValueError('This category changed. Refresh before removing it.')
            if conn.execute('SELECT id FROM cases WHERE category_id=? LIMIT 1', (category_id,)).fetchone():
                raise ValueError('This category is used by saved cases. Archive it instead.')
            conn.execute('DELETE FROM categories WHERE id=?', (category_id,))

    def upload(self, raw, source_label, directory: Path, principal_id, case_id=None):
        if not raw or len(raw) > 1_500_000:
            raise ValueError('Choose a PNG, JPEG or WebP image up to 1.5 MB')
        try:
            with Image.open(BytesIO(raw)) as image:
                if image.format not in {'PNG', 'JPEG', 'WEBP'} or image.width * image.height > 16_000_000 or getattr(image, 'n_frames', 1) != 1:
                    raise ValueError('Use a still PNG, JPEG or WebP image under 16 megapixels')
                image.verify()
            with Image.open(BytesIO(raw)) as image:
                image.load()
                clean = BytesIO()
                image.convert('RGBA').save(clean, format='PNG')
                data = clean.getvalue()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise ValueError('This image could not be read') from exc
        digest = hashlib.sha256(data).hexdigest()
        asset_id = 'art_' + uuid4().hex[:16]
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / f'{asset_id}.png'
        target.write_bytes(data)
        try:
            self.database.execute('INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at,uploaded_by,case_id) VALUES (?,?,?,?,?,?,?,?)',
                (asset_id, digest, 'image/png', str(target), source_label.strip()[:160] or 'Buyer recorded artwork', utc_now(), principal_id, case_id))
        except Exception:
            target.unlink(missing_ok=True)
            raise
        return {'id': asset_id, 'url': f'/api/catalogue-assets/{asset_id}'}
