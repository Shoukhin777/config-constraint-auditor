# Configuration Constraint Auditor

Created and owned by Shoukhin.

Check explicit scalar configuration requirements at normalized JSON Pointer locations without emitting configuration values.

## Usage

Python 3.10+; standard library only. Save this synthetic input as input.json:

```json
{
  "document": {
    "service": {
      "enabled": true,
      "workers": 4
    }
  },
  "rules": [
    {
      "id": "enable-check",
      "pointer": "/service/enabled",
      "op": "equals",
      "value": true
    },
    {
      "id": "worker-limit",
      "pointer": "/service/workers",
      "op": "integer_range",
      "minimum": 1,
      "maximum": 8
    }
  ]
}
```

```sh
python tool.py input.json
python -m unittest -v
```

Exit 0 means the supplied check passed, 1 means findings or proof mismatch, and 2 means invalid input.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | A JSON document and distinct rule IDs, JSON Pointers, and operators present, absent, equals, or integer_range with required operands. |
| Output | Per-rule pass/fail and reason code, count of failed rules and overall gate; no pointer paths or configuration values echoed. |
| Limitations | Checks only explicitly declared constraints; not full JSON Schema, secret detection or configuration security certification. Equal values must be exact same scalar type. Traversal supports objects and arrays. Missing paths and malformed traversal are distinguished; caller-chosen rule IDs can be sensitive. |

Use synthetic or authorized inputs; review source and examples before integration. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#Configuration #PolicyEngine #ConfigurationAudit #Devops #Automation #Python #UnlimitedbdLabs #OpenSource #OfflineTools

## License
MIT. See LICENSE.
