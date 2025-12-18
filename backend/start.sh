#!/bin/sh

echo "=== DeepMet2.0 Backend Starting ==="

# 运行数据库迁移
echo "Running database migrations..."
alembic upgrade head

# 导入示例数据
echo "Importing sample data..."
python -c "
from app.database import Base, engine
from app.models import Metabolite
from sqlalchemy.orm import sessionmaker
from app.models.metabolite import MetaboliteStatus

# 确保表存在
import asyncio
async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
asyncio.run(init())

# 同步导入数据
from sqlalchemy import create_engine
import os
sync_url = os.getenv('DATABASE_URL_SYNC', 'postgresql://postgres:postgres@db:5432/deepmet')
sync_engine = create_engine(sync_url)
Session = sessionmaker(bind=sync_engine)
session = Session()

# 检查是否已有数据
if session.query(Metabolite).first():
    print('Data already exists, skipping import')
else:
    sample_data = [
        {'metabolite_id': 'HMDB0000001', 'hmdb_id': 'HMDB0000001', 'name': '1-Methylhistidine', 'formula': 'C7H11N3O2', 'exact_mass': 169.0851, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000122', 'hmdb_id': 'HMDB0000122', 'name': 'D-Glucose', 'formula': 'C6H12O6', 'exact_mass': 180.0634, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic oxygen compounds', 'class_name': 'Organooxygen compounds', 'subclass': 'Carbohydrates'},
        {'metabolite_id': 'HMDB0000148', 'hmdb_id': 'HMDB0000148', 'name': 'L-Glutamic acid', 'formula': 'C5H9NO4', 'exact_mass': 147.0532, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000161', 'hmdb_id': 'HMDB0000161', 'name': 'L-Alanine', 'formula': 'C3H7NO2', 'exact_mass': 89.0477, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000190', 'hmdb_id': 'HMDB0000190', 'name': 'L-Lactic acid', 'formula': 'C3H6O3', 'exact_mass': 90.0317, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Hydroxy acids', 'subclass': 'Alpha hydroxy acids'},
        {'metabolite_id': 'HMDB0000064', 'hmdb_id': 'HMDB0000064', 'name': 'Creatine', 'formula': 'C4H9N3O2', 'exact_mass': 131.0695, 'status': MetaboliteStatus.QUANTIFIED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000187', 'hmdb_id': 'HMDB0000187', 'name': 'L-Serine', 'formula': 'C3H7NO3', 'exact_mass': 105.0426, 'status': MetaboliteStatus.DETECTED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000167', 'hmdb_id': 'HMDB0000167', 'name': 'L-Threonine', 'formula': 'C4H9NO3', 'exact_mass': 119.0582, 'status': MetaboliteStatus.DETECTED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000191', 'hmdb_id': 'HMDB0000191', 'name': 'L-Aspartic acid', 'formula': 'C4H7NO4', 'exact_mass': 133.0375, 'status': MetaboliteStatus.DETECTED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
        {'metabolite_id': 'HMDB0000168', 'hmdb_id': 'HMDB0000168', 'name': 'L-Asparagine', 'formula': 'C4H8N2O3', 'exact_mass': 132.0535, 'status': MetaboliteStatus.EXPECTED, 'superclass': 'Organic acids and derivatives', 'class_name': 'Carboxylic acids and derivatives', 'subclass': 'Amino acids'},
    ]
    for data in sample_data:
        session.add(Metabolite(**data))
    session.commit()
    print(f'Imported {len(sample_data)} metabolites')
session.close()
"

# 启动 FastAPI 服务
echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
