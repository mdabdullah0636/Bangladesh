# bangladesh-sdk

Python SDK with synchronous and asynchronous clients. Offline mode uses
`bangladesh-data`; online mode is opt-in and requires a configured API base URL.

```python
from bangladesh_sdk import Bangladesh

with Bangladesh(offline=True, language="bn-BD") as bd:
    print(bd.country.get())
```
