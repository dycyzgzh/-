from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class RebarSpec(BaseModel):
    count: int = Field(ge=0, description="钢筋根数")
    dia_mm: float = Field(ge=0, description="钢筋直径(mm)")


class CoeffSpec(BaseModel):
    fy_mpa: float = Field(default=400.0, gt=0, description="钢筋屈服强度标准值 (MPa)，原/新筋未单独指定时采用")
    fy_old_mpa: float | None = Field(default=None, gt=0, description="原纵筋屈服强度标准值 fy_old (MPa)，空则等同 fy_mpa")
    fy_new_mpa: float | None = Field(default=None, gt=0, description="新增纵筋屈服强度标准值 fy_new (MPa)，空则等同 fy_mpa")
    gamma_s: float = Field(default=1.15, gt=0, description="钢筋分项系数")
    gamma_c: float = Field(default=1.40, gt=0, description="混凝土分项系数")
    alpha1: float = Field(default=1.0, gt=0, description="混凝土等效矩形应力图系数 alpha1")
    beta1: float = Field(default=0.8, gt=0, description="混凝土等效矩形应力图系数 beta1")

    ef_conc_prod: float | None = Field(default=None, description="混凝土生产排放因子 (kg CO2e/m³)")
    ef_steel_prod: float | None = Field(default=None, description="钢筋生产排放因子 (kg CO2e/kg)")
    ef_conc_eol: float | None = Field(default=None, description="混凝土用完后排放因子 (kg CO2e/m³)")
    ef_steel_eol: float | None = Field(default=None, description="钢筋用完后排放因子 (kg CO2e/kg)")


class CalcRequest(BaseModel):
    calc_method: Literal[
        "bending_normal",
        "bending_shear",
        "axial_compression",
        "eccentric_compression",
        "column_shear",
        "axial_ratio",
        "shear_wall",
    ] = Field(default="bending_normal", description="承载力计算类型")

    b0_mm: float = Field(gt=0, description="原截面宽(mm)")
    h0_mm: float = Field(gt=0, description="原截面高(mm)")
    b1_mm: float = Field(gt=0, description="加固后截面宽(mm)")
    h1_mm: float = Field(gt=0, description="加固后截面高(mm)")

    fck_old_mpa: float = Field(gt=0, description="原混凝土强度特征值 fck (MPa)")
    fck_new_mpa: float = Field(gt=0, description="加固混凝土强度特征值 fck_new (MPa)")

    cover_old_mm: float = Field(default=30.0, ge=0, description="原结构保护层(mm)")
    cover_new_mm: float = Field(default=30.0, ge=0, description="加固层保护层(mm)")
    stirrup_dia_mm: float = Field(default=8.0, ge=0, description="箍筋直径(mm)")
    stirrup_spacing_mm: float = Field(default=150.0, gt=0, description="箍筋间距(mm)，用于受剪")
    stirrup_legs: int = Field(default=2, ge=0, description="箍筋肢数，用于受剪")

    rebar_old: RebarSpec
    rebar_new: RebarSpec

    member_length_m: float = Field(default=1.0, gt=0, description="构件长度(m)，用于材料与成本统计")

    price_conc_yuan_per_m3: float = Field(ge=0, description="混凝土单价(元/m³)")
    price_steel_yuan_per_kg: float = Field(ge=0, description="钢筋单价(元/kg)")

    demand_n_kn: float | None = Field(default=None, description="内力 N(kN)，用于轴压/偏心/轴压比校核")
    demand_m_knm: float | None = Field(default=None, description="内力 M(kN·m)，用于偏心受压校核")
    demand_v_kn: float | None = Field(default=None, description="内力 V(kN)，用于受剪校核")

    wall_thickness_mm: float | None = Field(default=None, description="剪力墙厚度(mm)，用于剪力墙受剪")
    wall_length_mm: float | None = Field(default=None, description="剪力墙墙肢长度(mm)，用于剪力墙受剪")

    province: str = Field(default="北京", description="用户所在省份（按省份定气候时使用）")
    lang: Literal["zh", "en"] = Field(default="zh", description="界面语言")

    climate_source: Literal["province", "climate"] = Field(
        default="province",
        description="气候来源：province 按省份推断；climate 直接指定气候区（与省份二选一）",
    )
    climate_type_direct: str | None = Field(
        default=None,
        description="直接指定气候区时使用（GB 建筑热工区划中文规范值，如 寒冷、夏热冬冷）",
    )

    coeff: CoeffSpec = Field(default_factory=CoeffSpec)

    @model_validator(mode="after")
    def validate_climate_input(self):
        if self.climate_source == "climate":
            if not (self.climate_type_direct and str(self.climate_type_direct).strip()):
                raise ValueError("选择「按气候区」时必须选择气候类型")
        return self


class CalcStep(BaseModel):
    title: str
    formula: str | None = None
    substitution: str | None = None
    result: str | None = None
    unit: str | None = None
    note: str | None = None


class CalcResponse(BaseModel):
    calc_method: str = Field(description="承载力计算类型")
    m_capacity_knm: float | None = Field(default=None, description="受弯承载力(kN·m)")
    n_capacity_kn: float | None = Field(default=None, description="轴压承载力(kN)")
    v_capacity_kn: float | None = Field(default=None, description="受剪承载力(kN)")
    axial_ratio: float | None = Field(default=None, description="轴压比")
    utilization: float | None = Field(default=None, description="内力/承载力校核系数")
    utilization_note: str | None = Field(default=None, description="校核说明")

    add_conc_m3: float = Field(description="新增混凝土体积(m³)")
    add_steel_kg: float = Field(description="新增钢筋重量(kg)")
    add_long_steel_kg: float | None = Field(default=None, description="新增纵向钢筋重量(kg)")
    add_stirrup_kg: float | None = Field(default=None, description="新增箍筋重量(kg)")
    cost_total_yuan: float = Field(description="总成本(元)")

    x_mm: float | None = Field(default=None, description="中和轴深度 x (mm)")
    a_mm: float | None = Field(default=None, description="等效受压区高度 a (mm)")
    yc_mm: float | None = Field(default=None, description="受压合力作用点 y_c (mm, 自顶边向下)")

    as_old_mm2: float | None = None
    as_new_mm2: float | None = None
    as_total_mm2: float | None = None

    d_old_mm: float | None = None
    d_new_mm: float | None = None

    fcd_old_mpa: float | None = None
    fcd_new_mpa: float | None = None
    fyd_mpa: float | None = None

    climate_type: str | None = Field(default=None, description="气候类型")
    suggestions: list[str] = Field(default_factory=list, description="方案建议")
    carbon_emission_production_kg: float | None = Field(default=None, description="生产阶段碳排放(kg CO2e)")
    carbon_emission_end_of_life_kg: float | None = Field(default=None, description="回收/处置阶段碳排放(kg CO2e)")
    carbon_emission_total_kg: float | None = Field(default=None, description="总生命周期碳排放(kg CO2e)")

    steel_scale: float | None = Field(default=None, description="钢筋应力缩放系数：1 表示按屈服；<1 表示降阶计算")
    calc_steps: list[CalcStep] = Field(default_factory=list, description="计算过程")
    warnings: list[str] = Field(default_factory=list)
