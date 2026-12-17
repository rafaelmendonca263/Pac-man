from pydantic import BaseModel, Field


class Config(BaseModel):
    highscore_filename: str
    levels: list[tuple[int, int]] = Field(min_length=10)
    lives: int = Field(ge=1)
    pacgum: int = Field(ge=1)
    pp_pacgum: int = Field(ge=1)
    pp_super_pacgum: int = Field(ge=1)
    pp_ghost: int = Field(ge=1)
    seed: int = Field(ge=0)
    lv_max_time: int = Field(ge=30)
