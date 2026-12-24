# 1Password REST API (programmatic updates via `python`)

When `op item create --template` silently drops custom-fields, call this endpoint:

```text
PUT /v1/items/{item_id}?vault_id={vault_uuid_or_name}
Host: api.1password.com
Content-Type: application/x-1password.v2+json
Auth: X-1Password-Automation: <token from op signin --raw --session>
```

Body structure:

```python
import base64, json
fields = [{"label": base64.b64encode(b"VARNAME").decode(),
           "value": base64.b64encode(b"value").decode(),
           "type": "FIELD", "purpose": "FIELD", "reference": ""}]
body = json.dumps({"name": base64.b64encode(b"ItemName").decode(),
                   "category_name": base64.b64encode(b"Secure Note").decode(),
                   "fields": fields, "notesPlain": ""})
```

After updating, read back via `op read "op://vault/ITEMNAME/FIELDNAME"`.
