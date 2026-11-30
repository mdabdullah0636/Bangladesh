# bangladesh-data

Offline-first Bangladesh reference data package. The initial scaffold includes
country metadata and a dataset registry; domain datasets remain empty until
source permissions and provenance are reviewed.

```python
from bangladesh_data import BangladeshData

bd = BangladeshData(language="bn-BD")
print(bd.country().name)
print(bd.datasets())
```
