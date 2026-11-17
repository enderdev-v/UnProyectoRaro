from typing import Literal
from pydantic import BaseModel, Field

class PokemonInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    type1: str = Field(min_length=1, max_length=20)
    type2: str | None = Field(default=None, max_length=20)
    hp: int = Field(ge=1, le=255)
    attack: int = Field(ge=1, le=255)
    defense: int = Field(ge=1, le=255)
    sp_atk: int = Field(ge=1, le=255)
    sp_def: int = Field(ge=1, le=255)
    speed: int = Field(ge=1, le=255)
    generation: int = Field(ge=1, le=9)
    legendary: bool = False
