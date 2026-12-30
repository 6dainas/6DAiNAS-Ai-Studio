import re

def validate(manifest):
    if not isinstance(manifest, dict): raise ValueError('manifest must be an object')
    if type(manifest.get('schema_version')) is not int or manifest['schema_version'] != 1: raise ValueError('unsupported version')
    if manifest.get('rights_confirmed') is not True: raise ValueError('rights confirmation required')
    if manifest.get('media_type') != 'audio/wav': raise ValueError('expected WAV')
    if manifest.get('language') not in ('ta','en','mul'): raise ValueError('unsupported language')
    if not isinstance(manifest.get('artifact_id'), str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', manifest['artifact_id']): raise ValueError('invalid artifact id')
    name=manifest.get('file')
    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]{0,120}\.wav',name): raise ValueError('invalid WAV basename')
    return manifest
