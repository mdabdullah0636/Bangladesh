from bangladesh_data import BangladeshData

bd = BangladeshData(language="bn-BD")
print(bd.country().model_dump())
print("Registered datasets:", bd.datasets())
