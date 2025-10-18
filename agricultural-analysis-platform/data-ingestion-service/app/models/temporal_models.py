from sqlalchemy import Column, Float, String, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
import uuid

Base = declarative_base()

class RawNDVIData(Base):
    __tablename__ = 'raw_ndvi_data'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    land_id = Column(UUID(as_uuid=True), ForeignKey('land_parcels.land_id'), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    ndvi_value = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    satellite_source = Column(String, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False)

class RawWeatherData(Base):
    __tablename__ = 'raw_weather_data'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    land_id = Column(UUID(as_uuid=True), ForeignKey('land_parcels.land_id'), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    temperature = Column(Float, nullable=False)
    rainfall = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    wind_speed = Column(Float, nullable=False)
    source = Column(String, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False)

class RawSoilData(Base):
    __tablename__ = 'raw_soil_data'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    land_id = Column(UUID(as_uuid=True), ForeignKey('land_parcels.land_id'), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    soil_moisture = Column(Float, nullable=False)
    ph_level = Column(Float, nullable=False)
    nitrogen = Column(Float, nullable=False)
    phosphorus = Column(Float, nullable=False)
    potassium = Column(Float, nullable=False)
    source = Column(String, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False)