from __future__ import annotations

from sqlalchemy import BigInteger, Column, Double, TIMESTAMP, text
from sqlalchemy.dialects.mysql import JSON as MYSQL_JSON

from .db import Base


class CalcRecord(Base):
    __tablename__ = "calc_records"

    id = Column(BigInteger, primary_key=True, autoincrement=True)

    b0_mm = Column(Double, nullable=False)
    h0_mm = Column(Double, nullable=False)
    b1_mm = Column(Double, nullable=False)
    h1_mm = Column(Double, nullable=False)

    fck_old_mpa = Column(Double, nullable=False)
    fck_new_mpa = Column(Double, nullable=False)

    cover_old_mm = Column(Double, nullable=False)
    cover_new_mm = Column(Double, nullable=False)
    stirrup_dia_mm = Column(Double, nullable=False)

    rebar_old = Column(MYSQL_JSON, nullable=False)
    rebar_new = Column(MYSQL_JSON, nullable=False)

    member_length_m = Column(Double, nullable=False)

    price_conc_yuan_per_m3 = Column(Double, nullable=False)
    price_steel_yuan_per_kg = Column(Double, nullable=False)

    coeff = Column(MYSQL_JSON, nullable=False)

    m_capacity_knm = Column(Double, nullable=False)
    add_conc_m3 = Column(Double, nullable=False)
    add_steel_kg = Column(Double, nullable=False)
    cost_total_yuan = Column(Double, nullable=False)

    result_details = Column(MYSQL_JSON, nullable=False)

    created_at = Column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
