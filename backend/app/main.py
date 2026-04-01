from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .calc import calc_jacket_capacity
from .schemas import CalcRequest, CalcResponse

app = FastAPI(title="RC Jacket Calculator (Upgraded Example)", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/calc", response_model=CalcResponse)
def calculate(payload: CalcRequest):
    result = calc_jacket_capacity(
        calc_method=payload.calc_method,
        b0_mm=payload.b0_mm,
        h0_mm=payload.h0_mm,
        b1_mm=payload.b1_mm,
        h1_mm=payload.h1_mm,
        fck_old_mpa=payload.fck_old_mpa,
        fck_new_mpa=payload.fck_new_mpa,
        cover_old_mm=payload.cover_old_mm,
        cover_new_mm=payload.cover_new_mm,
        stirrup_dia_mm=payload.stirrup_dia_mm,
        stirrup_spacing_mm=payload.stirrup_spacing_mm,
        stirrup_legs=payload.stirrup_legs,
        rebar_old_count=payload.rebar_old.count,
        rebar_old_dia_mm=payload.rebar_old.dia_mm,
        rebar_new_count=payload.rebar_new.count,
        rebar_new_dia_mm=payload.rebar_new.dia_mm,
        member_length_m=payload.member_length_m,
        price_conc_yuan_per_m3=payload.price_conc_yuan_per_m3,
        price_steel_yuan_per_kg=payload.price_steel_yuan_per_kg,
        demand_n_kn=payload.demand_n_kn,
        demand_m_knm=payload.demand_m_knm,
        demand_v_kn=payload.demand_v_kn,
        wall_thickness_mm=payload.wall_thickness_mm,
        wall_length_mm=payload.wall_length_mm,
        province=payload.province,
        lang=payload.lang,
        climate_source=payload.climate_source,
        climate_type_direct=payload.climate_type_direct,
        ef_conc_prod=payload.coeff.ef_conc_prod,
        ef_steel_prod=payload.coeff.ef_steel_prod,
        ef_conc_eol=payload.coeff.ef_conc_eol,
        ef_steel_eol=payload.coeff.ef_steel_eol,
        fy_mpa=payload.coeff.fy_mpa,
        fy_old_mpa=payload.coeff.fy_old_mpa,
        fy_new_mpa=payload.coeff.fy_new_mpa,
        gamma_s=payload.coeff.gamma_s,
        gamma_c=payload.coeff.gamma_c,
        alpha1=payload.coeff.alpha1,
        beta1=payload.coeff.beta1,
    )

    return CalcResponse(**result)
