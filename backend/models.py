"""Pydantic schemas for API request validation and response serialization."""

from typing import Optional
from pydantic import BaseModel, Field


# --- Authentication & Profile Schemas ---

class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=8, max_length=20)
    email: Optional[str] = Field(default="", max_length=120)
    password: str = Field(..., min_length=6, max_length=128)
    location: str = Field(..., min_length=2, max_length=100)
    preferred_language: str = Field(default="en", pattern="^(en|kn)$")
    farm_size_acres: float = Field(default=0.0, ge=0, le=10000)
    primary_crops: str = Field(default="", max_length=200)


class UserLogin(BaseModel):
    phone: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: Optional[str] = Field(default=None, max_length=120)
    location: Optional[str] = Field(default=None, min_length=2, max_length=100)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|kn)$")
    farm_size_acres: Optional[float] = Field(default=None, ge=0, le=10000)
    primary_crops: Optional[str] = Field(default=None, max_length=200)


class UserPublic(BaseModel):
    id: int
    full_name: str
    phone: str
    email: str
    location: str
    preferred_language: str
    farm_size_acres: float
    primary_crops: str
    created_at: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


# --- Crop Recommendation Schemas ---

class CropRecommendationRequest(BaseModel):
    nitrogen: float = Field(..., ge=0, le=300, description="Nitrogen content (kg/ha)")
    phosphorus: float = Field(..., ge=0, le=300, description="Phosphorus content (kg/ha)")
    potassium: float = Field(..., ge=0, le=300, description="Potassium content (kg/ha)")
    ph: float = Field(..., ge=0.0, le=14.0, description="Soil pH (0-14)")
    temperature: float = Field(..., ge=-10.0, le=60.0, description="Temperature in °C")
    humidity: float = Field(..., ge=0.0, le=100.0, description="Relative humidity in %")
    rainfall: float = Field(..., ge=0.0, le=5000.0, description="Rainfall in mm")
    location: str = Field(..., min_length=2, max_length=100, description="District or village")
    language: str = Field(default="en", pattern="^(en|kn)$")


class CropCandidate(BaseModel):
    crop: str
    crop_kn: str
    confidence: float


class CropRecommendationResponse(BaseModel):
    recommended_crop: str
    recommended_crop_kn: str
    confidence: float
    model_used: str
    top_alternatives: list[CropCandidate]
    soil_advisory: str
    location_note: str
    saved_record_id: int


# --- Chatbot Schemas ---

class ChatbotRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field(default="en", pattern="^(en|kn)$")


class ChatbotResponse(BaseModel):
    reply: str
    topic: str
    language: str
    suggestions: list[str]
