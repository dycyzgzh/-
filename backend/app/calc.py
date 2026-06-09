from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RebarLayer:
    count: int
    dia_mm: float
    depth_from_top_mm: float
    fy_mpa: float


def _resolve_fy_old_new(
    fy_mpa: float,
    fy_old_mpa: float | None,
    fy_new_mpa: float | None,
) -> tuple[float, float]:
    fo = float(fy_old_mpa) if fy_old_mpa is not None else float(fy_mpa)
    fn = float(fy_new_mpa) if fy_new_mpa is not None else float(fy_mpa)
    return fo, fn


PROVINCE_CLIMATE_MAP = {
    "黑龙江": "严寒",
    "吉林": "严寒",
    "内蒙古": "严寒",
    "新疆": "严寒/寒冷",
    "西藏": "严寒/温和",
    "青海": "严寒",
    "辽宁": "寒冷",
    "北京": "寒冷",
    "天津": "寒冷",
    "河北": "寒冷",
    "山东": "寒冷",
    "山西": "寒冷",
    "宁夏": "寒冷",
    "陕西": "寒冷",
    "河南": "寒冷",
    "甘肃": "寒冷",
    "上海": "夏热冬冷",
    "江苏": "夏热冬冷",
    "浙江": "夏热冬冷",
    "安徽": "夏热冬冷",
    "江西": "夏热冬冷",
    "湖北": "夏热冬冷",
    "湖南": "夏热冬冷",
    "重庆": "夏热冬冷",
    "四川": "夏热冬冷",
    "福建": "夏热冬冷/夏热冬暖",
    "广东": "夏热冬暖",
    "广西": "夏热冬暖",
    "海南": "夏热冬暖",
    "贵州": "夏热冬冷/温和",
    "云南": "温和/夏热冬暖",
    "香港": "夏热冬暖",
    "澳门": "夏热冬暖",
    "台湾": "夏热冬暖",
}

# 与省份映射及「直接选气候」共用，保证建议与展示一致
ZH_CLIMATE_TO_EN_DISPLAY = {
    "严寒": "Severe Cold",
    "寒冷": "Cold",
    "夏热冬冷": "Hot Summer and Cold Winter",
    "夏热冬暖": "Hot Summer and Warm Winter",
    "温和": "Mild",
    "严寒/寒冷": "Severe Cold / Cold",
    "严寒/温和": "Severe Cold / Mild",
    "夏热冬冷/夏热冬暖": "Hot Summer and Cold Winter / Hot Summer and Warm Winter",
    "夏热冬冷/温和": "Hot Summer and Cold Winter / Mild",
    "温和/夏热冬暖": "Mild / Hot Summer and Warm Winter",
    "通用气候": "General Climate",
}

GEO_CLIMATE_ZH_TO_EN_DISPLAY = {
    "季风气候区": "Monsoon Climate Zone",
    "海洋性气候区": "Marine Climate Zone",
    "大陆性气候区": "Continental Climate Zone",
    "高原山地气候区": "Plateau/Mountain Climate Zone",
    "干旱半干旱气候区": "Arid/Semi-Arid Climate Zone",
    "寒温带气候区": "Cold-Temperate Climate Zone",
    "通用气候区": "General Climate Zone",
}


def climate_zh_to_display(zh: str, lang: str = "zh") -> str:
    """将规范用中文气候区划转为界面展示串（中文或英文）。"""
    if lang == "en":
        if zh in ZH_CLIMATE_TO_EN_DISPLAY:
            return ZH_CLIMATE_TO_EN_DISPLAY.get(zh, "General Climate")
        return GEO_CLIMATE_ZH_TO_EN_DISPLAY.get(zh, "General Climate")
    return zh


def resolve_climate_type(
    *,
    province: str,
    lang: str = "zh",
    climate_source: str = "province",
    climate_type_direct: str | None = None,
) -> str:
    """
    climate_source: province — 由省份查表；climate — 使用 climate_type_direct（中文规范值）。
    """
    if climate_source == "climate" and climate_type_direct and str(climate_type_direct).strip():
        return climate_zh_to_display(str(climate_type_direct).strip(), lang)
    return get_climate_type(province or "北京", lang)


def get_climate_type(province: str, lang: str = "zh") -> str:
    res = PROVINCE_CLIMATE_MAP.get(province, "通用气候")
    if lang == "en":
        return ZH_CLIMATE_TO_EN_DISPLAY.get(res, "General Climate")
    return res

def get_suggestions(climate: str, results: dict, lang: str = "zh") -> list[str]:
    if lang == "zh":
        suggestions = ["建议定期检查加固界面的粘结状态。"]
        if "季风" in climate:
            suggestions.append("季风气候区：湿热与季节降雨明显，建议加强防水与界面耐久细部处理。")
        elif "海洋性" in climate:
            suggestions.append("海洋性气候区：空气湿度高、氯盐环境风险较高，建议加强钢筋防腐与保护层质量控制。")
        elif "大陆性" in climate:
            suggestions.append("大陆性气候区：年温差大，建议关注温度应力与收缩变形控制。")
        elif "高原山地" in climate:
            suggestions.append("高原山地气候区：昼夜温差与紫外线较强，建议重视早期养护和材料耐久性。")
        elif "干旱半干旱" in climate:
            suggestions.append("干旱半干旱气候区：蒸发强，建议加强保湿养护并控制早期收缩裂缝。")
        elif "寒温带" in climate:
            suggestions.append("寒温带气候区：冻融风险显著，建议提高抗冻等级并做好冬期施工措施。")
        elif "严寒" in climate:
            suggestions.append("严寒地区：建议选用抗冻等级较高的混凝土（如 F200 及以上）。")
            suggestions.append("严寒地区：施工时应采取防冻措施，确保新增混凝土的早期强度。")
        elif "寒冷" in climate:
            suggestions.append("寒冷地区：建议考虑冬季施工时的保温养护，防止冻害。")
        elif "夏热冬冷" in climate:
            suggestions.append("夏热冬冷地区：需注意混凝土浇筑后的湿润养护，防止干燥收缩裂缝。")
        elif "夏热冬暖" in climate:
            suggestions.append("夏热冬暖地区：环境湿度大，建议对钢筋进行防锈处理或采用高性能防渗混凝土。")
        elif "温和" in climate:
            suggestions.append("温和地区：气候适宜，按常规标准施工即可，重点关注界面处理。")

        if results.get("utilization") and results["utilization"] > 0.9:
            suggestions.append("预警：当前设计利用率已接近 1.0，建议增加截面尺寸或提高钢筋等级以提升安全储备。")
        elif results.get("utilization") and results["utilization"] < 0.5:
            suggestions.append("优化建议：当前利用率较低，可尝试减小新增截面尺寸以降低成本与碳排放。")
    else:
        # English suggestions
        suggestions = ["It is recommended to periodically check the bonding status of the reinforcement interface."]
        if "Monsoon" in climate:
            suggestions.append("Monsoon climate zone: distinct rainy seasons and humidity; strengthen waterproofing and interface durability details.")
        elif "Marine" in climate:
            suggestions.append("Marine climate zone: high humidity and chloride exposure risk; strengthen anti-corrosion measures and cover quality control.")
        elif "Continental" in climate:
            suggestions.append("Continental climate zone: large annual temperature swing; pay attention to thermal stress and shrinkage control.")
        elif "Plateau/Mountain" in climate:
            suggestions.append("Plateau/Mountain climate zone: strong UV and daily temperature swing; emphasize early curing and material durability.")
        elif "Arid/Semi-Arid" in climate:
            suggestions.append("Arid/Semi-Arid climate zone: high evaporation; strengthen moisture curing and early shrinkage crack control.")
        elif "Cold-Temperate" in climate:
            suggestions.append("Cold-Temperate climate zone: significant freeze-thaw risk; use higher frost resistance and winter construction protection.")
        elif "Severe" in climate:
            suggestions.append("Severe Cold Zone: It is recommended to use concrete with high frost resistance (e.g., F200 or above).")
            suggestions.append("Severe Cold Zone: Take anti-freezing measures during construction to ensure early strength of new concrete.")
        elif "Cold" in climate:
            suggestions.append("Cold Zone: Consider thermal insulation curing during winter construction to prevent frost damage.")
        elif "Hot Summer and Cold Winter" in climate:
            suggestions.append("Hot Summer and Cold Winter Zone: Pay attention to moist curing after concrete pouring to prevent drying shrinkage cracks.")
        elif "Hot Summer and Warm Winter" in climate:
            suggestions.append("Hot Summer and Warm Winter Zone: High environmental humidity, consider rust prevention for rebars or use high-performance impermeable concrete.")
        elif "Mild" in climate:
            suggestions.append("Mild Zone: Favorable climate, follow standard construction procedures with focus on interface treatment.")

        if results.get("utilization") and results["utilization"] > 0.9:
            suggestions.append("Warning: The current utilization is close to 1.0. Consider increasing section dimensions or rebar grade to improve safety margins.")
        elif results.get("utilization") and results["utilization"] < 0.5:
            suggestions.append("Optimization suggestion: The current utilization is low. Try reducing the additional section size to lower costs and carbon emissions.")

    return suggestions

def calc_carbon_emissions(
    add_conc_m3: float,
    add_steel_kg: float,
    ef_conc_prod: float | None = None,
    ef_steel_prod: float | None = None,
    ef_conc_eol: float | None = None,
    ef_steel_eol: float | None = None,
) -> dict:
    # Default emission factors (kg CO2e / unit) if not provided
    EF_CONC_PROD = ef_conc_prod if ef_conc_prod is not None else 280.0
    EF_STEEL_PROD = ef_steel_prod if ef_steel_prod is not None else 2.3
    EF_CONC_EOL = ef_conc_eol if ef_conc_eol is not None else 15.0
    EF_STEEL_EOL = ef_steel_eol if ef_steel_eol is not None else 0.15

    prod_conc = add_conc_m3 * EF_CONC_PROD
    prod_steel = add_steel_kg * EF_STEEL_PROD
    eol_conc = add_conc_m3 * EF_CONC_EOL
    eol_steel = add_steel_kg * EF_STEEL_EOL

    total_prod = prod_conc + prod_steel
    total_eol = eol_conc + eol_steel

    return {
        "carbon_emission_production_kg": float(total_prod),
        "carbon_emission_end_of_life_kg": float(total_eol),
        "carbon_emission_total_kg": float(total_prod + total_eol),
    }


def area_rebar_mm2(count: int, dia_mm: float) -> float:
    """
    计算钢筋面积 As (mm²)。
    """

    if count <= 0 or dia_mm <= 0:
        return 0.0
    return float(count) * math.pi * (float(dia_mm) ** 2) / 4.0


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _fmt(value: float | int | None, digits: int = 3) -> str:
    if value is None:
        return "-"
    try:
        v = float(value)
    except Exception:
        return str(value)
    if not math.isfinite(v):
        return "-"
    return f"{v:.{int(digits)}f}"


def _step(
    *,
    title: str,
    formula: str | None = None,
    substitution: str | None = None,
    result: str | None = None,
    unit: str | None = None,
    note: str | None = None,
) -> dict:
    return {
        "title": title,
        "formula": formula,
        "substitution": substitution,
        "result": result,
        "unit": unit,
        "note": note,
    }


def calc_stirrup_weight_kg(
    *,
    b_mm: float,
    h_mm: float,
    cover_mm: float,
    stirrup_dia_mm: float,
    stirrup_spacing_mm: float,
    stirrup_legs: int,
    member_length_m: float,
) -> dict:
    if member_length_m <= 0 or stirrup_dia_mm <= 0 or stirrup_spacing_mm <= 0:
        return {"stirrup_kg": 0.0, "stirrup_count": 0.0, "stirrup_len_m": 0.0}

    b_clear_mm = max(0.0, float(b_mm) - 2.0 * float(cover_mm))
    h_clear_mm = max(0.0, float(h_mm) - 2.0 * float(cover_mm))
    loop_len_mm = 2.0 * (b_clear_mm + h_clear_mm)
    loop_len_m = loop_len_mm / 1000.0

    count = (float(member_length_m) * 1000.0) / float(stirrup_spacing_mm)
    count = max(0.0, count)

    leg_factor = max(1.0, float(stirrup_legs) / 2.0) if stirrup_legs > 0 else 0.0
    total_len_m = loop_len_m * count * leg_factor

    steel_density_kg_per_m3 = 7850.0
    area_m2 = area_rebar_mm2(1, stirrup_dia_mm) * 1e-6
    kg = area_m2 * total_len_m * steel_density_kg_per_m3

    return {"stirrup_kg": float(kg), "stirrup_count": float(count), "stirrup_len_m": float(total_len_m)}


def calc_jacket_bending_capacity_gb_style(
    *,
    b0_mm: float,
    h0_mm: float,
    b1_mm: float,
    h1_mm: float,
    fck_old_mpa: float,
    fck_new_mpa: float,
    cover_old_mm: float,
    cover_new_mm: float,
    stirrup_dia_mm: float,
    stirrup_spacing_mm: float = 150.0,
    stirrup_legs: int = 2,
    rebar_old_count: int,
    rebar_old_dia_mm: float,
    rebar_new_count: int,
    rebar_new_dia_mm: float,
    member_length_m: float,
    price_conc_yuan_per_m3: float,
    price_steel_yuan_per_kg: float,
    lang: str = "zh",
    fy_mpa: float = 400.0,
    fy_old_mpa: float | None = None,
    fy_new_mpa: float | None = None,
    gamma_s: float = 1.15,
    gamma_c: float = 1.40,
    alpha1: float = 1.0,
    beta1: float = 0.8,
) -> dict:
    """
    增大截面（外包混凝土 + 新增纵筋）受弯承载力计算（演示版，GB50010 风格的“矩形应力图 + 平衡方程”）。

    本函数做了“比基础示例更接近工程输入”的升级：
    1) 老/新混凝土强度分别参与受压区合力（叠合应力块按分区面积求和）；
    2) 支持输入保护层、箍筋直径，从而区分原纵筋与新增纵筋的有效高度；
    3) 输出中间量（中和轴深度、受压合力作用点等），便于核对；
    4) 若钢筋过多导致“受压区不足以平衡（Cmax < T_yield）”，会自动降阶处理给出可计算结果并返回告警信息。

    重要说明：
    - 规范系数（alpha1、beta1、材料分项系数等）请根据你采用的规范条文核对；这里提供可运行示例。
    - 受弯形式默认为“正截面单向受弯、受拉纵筋在截面底部”；未考虑受压钢筋、二阶效应、受剪等。
    - 外包加固默认“上下左右对称加固”，即原截面位于加固后截面中心；若工程为单侧加固，需要扩展几何模型。
    """

    warnings: list[str] = []
    calc_steps: list[dict] = []

    if b0_mm <= 0 or h0_mm <= 0 or b1_mm <= 0 or h1_mm <= 0:
        raise ValueError("截面尺寸必须为正数。")
    if b1_mm < b0_mm or h1_mm < h0_mm:
        raise ValueError("加固后截面尺寸必须不小于原截面尺寸。")
    if fck_old_mpa <= 0 or fck_new_mpa <= 0:
        raise ValueError("混凝土强度必须为正数。")
    if member_length_m <= 0:
        raise ValueError("构件长度必须为正数。")

    t_top_mm = (h1_mm - h0_mm) / 2.0
    t_side_mm = (b1_mm - b0_mm) / 2.0
    if t_top_mm < 0 or t_side_mm < 0:
        raise ValueError("几何参数异常：请检查 b0/h0 与 b1/h1。")

    fcd_old_mpa = fck_old_mpa / gamma_c
    fcd_new_mpa = fck_new_mpa / gamma_c
    fy_o, fy_n = _resolve_fy_old_new(fy_mpa, fy_old_mpa, fy_new_mpa)
    fyd_old_mpa = fy_o / gamma_s
    fyd_new_mpa = fy_n / gamma_s

    titles = {
        "zh": {
            "strength": "材料设计强度",
            "rebar_area": "纵筋面积",
            "eff_height": "有效高度（自顶边向下）",
            "tension_force": "受拉钢筋合力（按屈服）",
            "rebar_scale": "钢筋降阶（受压区不足以平衡）",
            "balance": "平衡求中和轴与受压合力",
            "bending": "受弯承载力",
            "materials": "材料用量与成本",
            "shear": "受剪承载力（简化）",
            "shear_check": "受剪校核",
            "axial": "轴心受压承载力（简化）",
            "axial_check": "轴压校核",
            "axial_ratio": "轴压比",
            "wall_shear": "剪力墙受剪承载力（简化）",
            "ecc_axial": "轴压承载力（简化）",
            "ecc_bending": "受弯承载力（用于偏心受压校核）",
            "ecc_check": "偏心受压校核（简化）",
        },
        "en": {
            "strength": "Material Design Strength",
            "rebar_area": "Rebar Area",
            "eff_height": "Effective Height (from top)",
            "tension_force": "Tension Force (at yield)",
            "rebar_scale": "Rebar Scaling (insufficient compression zone)",
            "balance": "Balance Equation for Neutral Axis",
            "bending": "Bending Capacity",
            "materials": "Material Quantities and Cost",
            "shear": "Shear Capacity (simplified)",
            "shear_check": "Shear Check",
            "axial": "Axial Compression Capacity (simplified)",
            "axial_check": "Axial Compression Check",
            "axial_ratio": "Axial Ratio",
            "wall_shear": "Shear Wall Shear Capacity (simplified)",
            "ecc_axial": "Axial Capacity (simplified)",
            "ecc_bending": "Bending Capacity (for eccentric check)",
            "ecc_check": "Eccentric Compression Check (simplified)",
        }
    }
    cur_t = titles.get(lang, titles["zh"])
    warn_t = {
        "zh": {
            "rebar_scale": "受压区最大合力小于钢筋屈服拉力：按“钢筋不完全屈服”进行降阶计算（演示处理）。",
        },
        "en": {
            "rebar_scale": "Max compression force is less than steel yield tension: reduced steel force assumed (demo handling).",
        },
    }.get(lang, {
        "rebar_scale": "受压区最大合力小于钢筋屈服拉力：按“钢筋不完全屈服”进行降阶计算（演示处理）。",
    })

    as_old_mm2 = area_rebar_mm2(rebar_old_count, rebar_old_dia_mm)
    as_new_mm2 = area_rebar_mm2(rebar_new_count, rebar_new_dia_mm)
    as_total_mm2 = as_old_mm2 + as_new_mm2
    fyd_mpa_repr = float(fyd_old_mpa)
    if as_total_mm2 > 0:
        fyd_mpa_repr = float((fyd_old_mpa * as_old_mm2 + fyd_new_mpa * as_new_mm2) / as_total_mm2)

    calc_steps.append(
        _step(
            title=cur_t["strength"],
            formula=r"f_{cd} = \frac{f_{ck}}{\gamma_c}, \quad f_{yd,i} = \frac{f_{y,i}}{\gamma_s}",
            substitution=f"f_{{cd,old}}=\\frac{{{_fmt(fck_old_mpa,3)}}}{{{_fmt(gamma_c,3)}}}, \\quad f_{{cd,new}}=\\frac{{{_fmt(fck_new_mpa,3)}}}{{{_fmt(gamma_c,3)}}}, \\quad f_{{y,old}}={_fmt(fy_o,1)}, \\quad f_{{y,new}}={_fmt(fy_n,1)}",
            result=f"f_{{cd,old}}={_fmt(fcd_old_mpa,3)}, \\quad f_{{cd,new}}={_fmt(fcd_new_mpa,3)}, \\quad f_{{yd,old}}={_fmt(fyd_old_mpa,3)}, \\quad f_{{yd,new}}={_fmt(fyd_new_mpa,3)}",
            unit="MPa",
        )
    )

    calc_steps.append(
        _step(
            title=cur_t["rebar_area"],
            formula=r"A_s = n \cdot \frac{\pi \cdot d^2}{4}",
            substitution=f"A_{{s,old}}={rebar_old_count} \\cdot \\frac{{\\pi \\cdot {_fmt(rebar_old_dia_mm,1)}^2}}{{4}}, \\quad A_{{s,new}}={rebar_new_count} \\cdot \\frac{{\\pi \\cdot {_fmt(rebar_new_dia_mm,1)}^2}}{{4}}",
            result=f"A_{{s,old}}={_fmt(as_old_mm2,1)}, \\quad A_{{s,new}}={_fmt(as_new_mm2,1)}, \\quad A_{{s,total}}={_fmt(as_total_mm2,1)}",
            unit="mm^2",
        )
    )

    d_old_mm = t_top_mm + (h0_mm - cover_old_mm - stirrup_dia_mm - rebar_old_dia_mm / 2.0)
    d_new_mm = h1_mm - cover_new_mm - stirrup_dia_mm - rebar_new_dia_mm / 2.0
    calc_steps.append(
        _step(
            title=cur_t["eff_height"],
            formula=r"d_{old} = t_{top} + (h_0 - c_{old} - d_{sv} - \frac{d_{old}}{2}), \quad d_{new} = h_1 - c_{new} - d_{sv} - \frac{d_{new}}{2}",
            substitution=f"t_{{top}}={_fmt(t_top_mm,1)}, \\quad d_{{old}}={_fmt(t_top_mm,1)}+({_fmt(h0_mm,1)}-{_fmt(cover_old_mm,1)}-{_fmt(stirrup_dia_mm,1)}-\\frac{{{_fmt(rebar_old_dia_mm,1)}}}{{2}}), \\quad d_{{new}}={_fmt(h1_mm,1)}-{_fmt(cover_new_mm,1)}-{_fmt(stirrup_dia_mm,1)}-\\frac{{{_fmt(rebar_new_dia_mm,1)}}}{{2}}",
            result=f"d_{{old}}={_fmt(d_old_mm,1)}, \\quad d_{{new}}={_fmt(d_new_mm,1)}",
            unit="mm",
        )
    )

    if as_old_mm2 > 0 and d_old_mm <= 0:
        raise ValueError("原纵筋有效高度 d_old 计算为非正，请检查保护层/箍筋/钢筋直径。")
    if as_new_mm2 > 0 and d_new_mm <= 0:
        raise ValueError("新增纵筋有效高度 d_new 计算为非正，请检查保护层/箍筋/钢筋直径。")

    layers: list[RebarLayer] = []
    if as_old_mm2 > 0:
        layers.append(
            RebarLayer(
                count=rebar_old_count,
                dia_mm=rebar_old_dia_mm,
                depth_from_top_mm=d_old_mm,
                fy_mpa=fy_o,
            )
        )
    if as_new_mm2 > 0:
        layers.append(
            RebarLayer(
                count=rebar_new_count,
                dia_mm=rebar_new_dia_mm,
                depth_from_top_mm=d_new_mm,
                fy_mpa=fy_n,
            )
        )

    if not layers:
        raise ValueError("原纵筋与新增纵筋均为 0，无法进行受弯承载力计算。")

    def calc_compression_block(x_mm: float) -> tuple[float, float, float, float, float]:
        """
        给定中和轴深度 x（从截面顶边向下），返回：
        - C (N)
        - y_c (mm): 受压合力作用点（从顶边向下）
        - a (mm): 等效受压区高度 a = beta1*x
        - A_old (mm²): 受压区中“原混凝土”面积
        - A_new (mm²): 受压区中“新增混凝土”面积
        """

        x_mm = _clamp(float(x_mm), 0.0, h1_mm)
        a_mm = _clamp(beta1 * x_mm, 0.0, h1_mm)

        h1_top = min(a_mm, t_top_mm)
        h2_mid = max(0.0, min(a_mm, t_top_mm + h0_mm) - t_top_mm)
        h3_bot = max(0.0, a_mm - (t_top_mm + h0_mm))

        a_old = b0_mm * h2_mid
        a_new = b1_mm * h1_top + (b1_mm - b0_mm) * h2_mid + b1_mm * h3_bot

        if a_old + a_new <= 0:
            return 0.0, 0.0, a_mm, 0.0, 0.0

        y_top = h1_top / 2.0 if h1_top > 0 else 0.0
        y_mid = (t_top_mm + h2_mid / 2.0) if h2_mid > 0 else 0.0
        y_bot = (t_top_mm + h0_mm + h3_bot / 2.0) if h3_bot > 0 else 0.0

        q_old = a_old * y_mid if a_old > 0 else 0.0
        q_new = 0.0
        if h1_top > 0:
            q_new += (b1_mm * h1_top) * y_top
        if h2_mid > 0:
            q_new += ((b1_mm - b0_mm) * h2_mid) * y_mid
        if h3_bot > 0:
            q_new += (b1_mm * h3_bot) * y_bot

        denom = (fcd_old_mpa * a_old) + (fcd_new_mpa * a_new)
        if denom <= 0:
            return 0.0, 0.0, a_mm, a_old, a_new

        y_c = (fcd_old_mpa * q_old + fcd_new_mpa * q_new) / denom
        c_n = alpha1 * denom  # MPa*mm² = N
        return float(c_n), float(y_c), float(a_mm), float(a_old), float(a_new)

    def tension_force_yield_n() -> tuple[float, list[float]]:
        """
        计算“假定各受拉钢筋均达到屈服”的总拉力 T_yield（N），以及各层拉力列表。
        """

        forces: list[float] = []
        for layer in layers:
            a_s = area_rebar_mm2(layer.count, layer.dia_mm)
            fyd_i = float(layer.fy_mpa) / gamma_s
            forces.append(a_s * fyd_i)
        return float(sum(forces)), forces

    t_yield_n, t_layers_yield = tension_force_yield_n()
    calc_steps.append(
        _step(
            title=cur_t["tension_force"],
            formula=r"T = \sum (A_{s,i} \cdot f_{yd,i})",
            substitution=f"A_{{s,old}} f_{{yd,old}} + A_{{s,new}} f_{{yd,new}}",
            result=_fmt(t_yield_n,2),
            unit="N",
        )
    )

    c_max_n, _, _, _, _ = calc_compression_block(h1_mm)
    steel_scale = 1.0
    if c_max_n <= 0:
        raise ValueError("受压区合力计算失败：请检查几何参数。")
    if c_max_n < t_yield_n:
        warnings.append(warn_t["rebar_scale"])
        steel_scale = c_max_n / t_yield_n

    target_t_n = t_yield_n * steel_scale
    if steel_scale != 1.0:
        calc_steps.append(
            _step(
                title=cur_t["rebar_scale"],
                formula=r"scale = \frac{C_{max}}{T_{yield}}, \quad T = scale \cdot T_{yield}",
                substitution=f"C_{{max}}={_fmt(c_max_n,2)}, \\quad T_{{yield}}={_fmt(t_yield_n,2)}",
                result=f"scale={_fmt(steel_scale,3)}, \\quad T={_fmt(target_t_n,2)}",
                unit="N",
            )
        )

    def f_balance(x_mm: float) -> float:
        c_n, _, _, _, _ = calc_compression_block(x_mm)
        return c_n - target_t_n

    x_lo = 1e-6
    x_hi = h1_mm
    f_lo = f_balance(x_lo)
    f_hi = f_balance(x_hi)

    if f_lo > 0:
        x_star = x_lo
    elif f_hi < 0:
        x_star = x_hi
    else:
        x_star = x_hi
        for _ in range(80):
            x_mid = (x_lo + x_hi) / 2.0
            f_mid = f_balance(x_mid)
            if abs(f_mid) < 1e-6:
                x_star = x_mid
                break
            if f_mid > 0:
                x_hi = x_mid
            else:
                x_lo = x_mid
            x_star = (x_lo + x_hi) / 2.0

    c_n, y_c_mm, a_mm, a_old_mm2, a_new_mm2 = calc_compression_block(x_star)
    calc_steps.append(
        _step(
            title=cur_t["balance"],
            formula=r"C(x) = T, \quad a = \beta_1 \cdot x",
            substitution=f"x={_fmt(x_star,2)}, \\quad a={_fmt(a_mm,2)}, \\quad A_{{old}}={_fmt(a_old_mm2,1)}, \\quad A_{{new}}={_fmt(a_new_mm2,1)}",
            result=f"C={_fmt(c_n,2)}, \\quad y_c={_fmt(y_c_mm,2)}",
            unit=r"N, \ mm",
        )
    )

    t_layers_n = [v * steel_scale for v in t_layers_yield]

    m_n_mm = 0.0
    for layer, t_i in zip(layers, t_layers_n, strict=True):
        lever = layer.depth_from_top_mm - y_c_mm
        m_n_mm += t_i * lever

    m_capacity_knm = float(m_n_mm / 1e6)
    calc_steps.append(
        _step(
            title=cur_t["bending"],
            formula=r"M = \sum (T_i \cdot (d_i - y_c))",
            substitution=f"M={_fmt(m_n_mm,2)} \\text{{ N}} \\cdot \\text{{mm}}",
            result=_fmt(m_capacity_knm,2),
            unit=r"kN \cdot m",
        )
    )

    add_area_mm2 = (b1_mm * h1_mm) - (b0_mm * h0_mm)
    add_area_mm2 = max(add_area_mm2, 0.0)
    add_conc_m3 = add_area_mm2 * 1e-6 * member_length_m

    steel_density_kg_per_m3 = 7850.0
    add_long_steel_kg = as_new_mm2 * 1e-6 * member_length_m * steel_density_kg_per_m3
    stirrup = calc_stirrup_weight_kg(
        b_mm=b1_mm,
        h_mm=h1_mm,
        cover_mm=cover_new_mm,
        stirrup_dia_mm=stirrup_dia_mm,
        stirrup_spacing_mm=stirrup_spacing_mm,
        stirrup_legs=stirrup_legs,
        member_length_m=member_length_m,
    )
    add_stirrup_kg = float(stirrup["stirrup_kg"])
    add_steel_kg = float(add_long_steel_kg + add_stirrup_kg)

    cost_conc = add_conc_m3 * price_conc_yuan_per_m3
    cost_steel = add_steel_kg * price_steel_yuan_per_kg
    cost_total = float(cost_conc + cost_steel)
    calc_steps.append(
        _step(
            title=cur_t["materials"],
            formula=r"V_{add} = \Delta A \cdot L, \quad m_{long} = A_{s,new} \cdot L \cdot \rho, \quad m_{st} = A_{sv} \cdot l_{st} \cdot \rho",
            substitution=f"V_{{add}}={_fmt(add_conc_m3,6)}, \\quad m_{{long}}={_fmt(add_long_steel_kg,3)}, \\quad m_{{st}}={_fmt(add_stirrup_kg,3)}, \\quad p_c={_fmt(price_conc_yuan_per_m3,2)}, \\quad p_s={_fmt(price_steel_yuan_per_kg,2)}",
            result=_fmt(cost_total,2),
            unit="元" if lang == "zh" else "CNY",
        )
    )

    return {
        "calc_method": "bending_normal",
        "m_capacity_knm": float(m_capacity_knm),
        "x_mm": float(x_star),
        "a_mm": float(a_mm),
        "yc_mm": float(y_c_mm),
        "c_n": float(c_n),
        "t_n": float(target_t_n),
        "steel_scale": float(steel_scale),
        "as_old_mm2": float(as_old_mm2),
        "as_new_mm2": float(as_new_mm2),
        "as_total_mm2": float(as_total_mm2),
        "d_old_mm": float(d_old_mm) if as_old_mm2 > 0 else None,
        "d_new_mm": float(d_new_mm) if as_new_mm2 > 0 else None,
        "a_old_comp_mm2": float(a_old_mm2),
        "a_new_comp_mm2": float(a_new_mm2),
        "fcd_old_mpa": float(fcd_old_mpa),
        "fcd_new_mpa": float(fcd_new_mpa),
        "fyd_mpa": float(fyd_mpa_repr),
        "add_conc_m3": float(add_conc_m3),
        "add_steel_kg": float(add_steel_kg),
        "add_long_steel_kg": float(add_long_steel_kg),
        "add_stirrup_kg": float(add_stirrup_kg),
        "cost_total_yuan": cost_total,
        "calc_steps": calc_steps,
        "warnings": warnings,
    }


def calc_materials_cost(
    *,
    b0_mm: float,
    h0_mm: float,
    b1_mm: float,
    h1_mm: float,
    rebar_new_count: int,
    rebar_new_dia_mm: float,
    member_length_m: float,
    price_conc_yuan_per_m3: float,
    price_steel_yuan_per_kg: float,
    cover_new_mm: float,
    stirrup_dia_mm: float,
    stirrup_spacing_mm: float,
    stirrup_legs: int,
) -> dict:
    add_area_mm2 = (b1_mm * h1_mm) - (b0_mm * h0_mm)
    add_area_mm2 = max(add_area_mm2, 0.0)
    add_conc_m3 = add_area_mm2 * 1e-6 * member_length_m

    steel_density_kg_per_m3 = 7850.0
    as_new_mm2 = area_rebar_mm2(rebar_new_count, rebar_new_dia_mm)
    add_long_steel_kg = as_new_mm2 * 1e-6 * member_length_m * steel_density_kg_per_m3
    stirrup = calc_stirrup_weight_kg(
        b_mm=b1_mm,
        h_mm=h1_mm,
        cover_mm=cover_new_mm,
        stirrup_dia_mm=stirrup_dia_mm,
        stirrup_spacing_mm=stirrup_spacing_mm,
        stirrup_legs=stirrup_legs,
        member_length_m=member_length_m,
    )
    add_stirrup_kg = float(stirrup["stirrup_kg"])
    add_steel_kg = float(add_long_steel_kg + add_stirrup_kg)

    cost_conc = add_conc_m3 * price_conc_yuan_per_m3
    cost_steel = add_steel_kg * price_steel_yuan_per_kg
    cost_total = float(cost_conc + cost_steel)

    return {
        "as_new_mm2": float(as_new_mm2),
        "add_conc_m3": float(add_conc_m3),
        "add_steel_kg": float(add_steel_kg),
        "add_long_steel_kg": float(add_long_steel_kg),
        "add_stirrup_kg": float(add_stirrup_kg),
        "cost_total_yuan": cost_total,
    }


def calc_jacket_capacity(
    *,
    calc_method: str,
    b0_mm: float,
    h0_mm: float,
    b1_mm: float,
    h1_mm: float,
    fck_old_mpa: float,
    fck_new_mpa: float,
    cover_old_mm: float,
    cover_new_mm: float,
    stirrup_dia_mm: float,
    stirrup_spacing_mm: float,
    stirrup_legs: int,
    rebar_old_count: int,
    rebar_old_dia_mm: float,
    rebar_new_count: int,
    rebar_new_dia_mm: float,
    member_length_m: float,
    price_conc_yuan_per_m3: float,
    price_steel_yuan_per_kg: float,
    demand_n_kn: float | None,
    demand_m_knm: float | None,
    demand_v_kn: float | None,
    wall_thickness_mm: float | None,
    wall_length_mm: float | None,
    province: str = "北京",
    lang: str = "zh",
    climate_source: str = "province",
    climate_type_direct: str | None = None,
    ef_conc_prod: float | None = None,
    ef_steel_prod: float | None = None,
    ef_conc_eol: float | None = None,
    ef_steel_eol: float | None = None,
    fy_mpa: float,
    fy_old_mpa: float | None = None,
    fy_new_mpa: float | None = None,
    gamma_s: float,
    gamma_c: float,
    alpha1: float,
    beta1: float,
) -> dict:
    climate = resolve_climate_type(
        province=province,
        lang=lang,
        climate_source=climate_source,
        climate_type_direct=climate_type_direct,
    )

    if calc_method == "bending_normal":
        out = calc_jacket_bending_capacity_gb_style(
            b0_mm=b0_mm,
            h0_mm=h0_mm,
            b1_mm=b1_mm,
            h1_mm=h1_mm,
            fck_old_mpa=fck_old_mpa,
            fck_new_mpa=fck_new_mpa,
            cover_old_mm=cover_old_mm,
            cover_new_mm=cover_new_mm,
            stirrup_dia_mm=stirrup_dia_mm,
            stirrup_spacing_mm=stirrup_spacing_mm,
            stirrup_legs=stirrup_legs,
            rebar_old_count=rebar_old_count,
            rebar_old_dia_mm=rebar_old_dia_mm,
            rebar_new_count=rebar_new_count,
            rebar_new_dia_mm=rebar_new_dia_mm,
            member_length_m=member_length_m,
            price_conc_yuan_per_m3=price_conc_yuan_per_m3,
            price_steel_yuan_per_kg=price_steel_yuan_per_kg,
            lang=lang,
            fy_mpa=fy_mpa,
            fy_old_mpa=fy_old_mpa,
            fy_new_mpa=fy_new_mpa,
            gamma_s=gamma_s,
            gamma_c=gamma_c,
            alpha1=alpha1,
            beta1=beta1,
        )
    else:
        # Fallback to other methods implemented below
        out = _calc_jacket_other_methods(
            calc_method=calc_method,
            b0_mm=b0_mm,
            h0_mm=h0_mm,
            b1_mm=b1_mm,
            h1_mm=h1_mm,
            fck_old_mpa=fck_old_mpa,
            fck_new_mpa=fck_new_mpa,
            cover_old_mm=cover_old_mm,
            cover_new_mm=cover_new_mm,
            stirrup_dia_mm=stirrup_dia_mm,
            stirrup_spacing_mm=stirrup_spacing_mm,
            stirrup_legs=stirrup_legs,
            rebar_old_count=rebar_old_count,
            rebar_old_dia_mm=rebar_old_dia_mm,
            rebar_new_count=rebar_new_count,
            rebar_new_dia_mm=rebar_new_dia_mm,
            member_length_m=member_length_m,
            price_conc_yuan_per_m3=price_conc_yuan_per_m3,
            price_steel_yuan_per_kg=price_steel_yuan_per_kg,
            demand_n_kn=demand_n_kn,
            demand_m_knm=demand_m_knm,
            demand_v_kn=demand_v_kn,
            wall_thickness_mm=wall_thickness_mm,
            wall_length_mm=wall_length_mm,
            lang=lang,
            fy_mpa=fy_mpa,
            fy_old_mpa=fy_old_mpa,
            fy_new_mpa=fy_new_mpa,
            gamma_s=gamma_s,
            gamma_c=gamma_c,
            alpha1=alpha1,
            beta1=beta1,
        )

    if calc_method == "bending_normal" and demand_m_knm is not None:
        mrd = out.get("m_capacity_knm")
        if mrd is not None and float(mrd) > 0 and math.isfinite(float(demand_m_knm)):
            out["utilization"] = float(demand_m_knm) / float(mrd)
            out["utilization_note"] = r"u = \frac{M}{M_{Rd}}"

    # Post-process results with common fields
    carbon = calc_carbon_emissions(
        out.get("add_conc_m3", 0.0),
        out.get("add_steel_kg", 0.0),
        ef_conc_prod=ef_conc_prod,
        ef_steel_prod=ef_steel_prod,
        ef_conc_eol=ef_conc_eol,
        ef_steel_eol=ef_steel_eol,
    )
    out.update(carbon)
    out["climate_type"] = climate
    out["suggestions"] = get_suggestions(climate, out, lang)

    return out

def _calc_jacket_other_methods(
    *,
    calc_method: str,
    b0_mm: float,
    h0_mm: float,
    b1_mm: float,
    h1_mm: float,
    fck_old_mpa: float,
    fck_new_mpa: float,
    cover_old_mm: float,
    cover_new_mm: float,
    stirrup_dia_mm: float,
    stirrup_spacing_mm: float,
    stirrup_legs: int,
    rebar_old_count: int,
    rebar_old_dia_mm: float,
    rebar_new_count: int,
    rebar_new_dia_mm: float,
    member_length_m: float,
    price_conc_yuan_per_m3: float,
    price_steel_yuan_per_kg: float,
    demand_n_kn: float | None,
    demand_m_knm: float | None,
    demand_v_kn: float | None,
    wall_thickness_mm: float | None,
    wall_length_mm: float | None,
    lang: str = "zh",
    fy_mpa: float,
    fy_old_mpa: float | None = None,
    fy_new_mpa: float | None = None,
    gamma_s: float,
    gamma_c: float,
    alpha1: float,
    beta1: float,
) -> dict:

    warnings: list[str] = []
    calc_steps: list[dict] = []
    
    titles = {
        "zh": {
            "strength": "材料设计强度",
            "rebar_area": "纵筋面积",
            "materials": "材料用量与成本",
            "shear": "受剪承载力（简化）",
            "shear_check": "受剪校核",
            "axial": "轴心受压承载力（简化）",
            "axial_check": "轴压校核",
            "axial_ratio": "轴压比",
            "wall_shear": "剪力墙受剪承载力（简化）",
            "ecc_axial": "轴压承载力（简化）",
            "ecc_bending": "受弯承载力（用于偏心受压校核）",
            "ecc_check": "偏心受压校核（简化）",
        },
        "en": {
            "strength": "Material Design Strength",
            "rebar_area": "Rebar Area",
            "materials": "Material Quantities and Cost",
            "shear": "Shear Capacity (simplified)",
            "shear_check": "Shear Check",
            "axial": "Axial Compression Capacity (simplified)",
            "axial_check": "Axial Compression Check",
            "axial_ratio": "Axial Ratio",
            "wall_shear": "Shear Wall Shear Capacity (simplified)",
            "ecc_axial": "Axial Capacity (simplified)",
            "ecc_bending": "Bending Capacity (for eccentric check)",
            "ecc_check": "Eccentric Compression Check (simplified)",
        }
    }
    cur_t = titles.get(lang, titles["zh"])

    mats = calc_materials_cost(
        b0_mm=b0_mm,
        h0_mm=h0_mm,
        b1_mm=b1_mm,
        h1_mm=h1_mm,
        rebar_new_count=rebar_new_count,
        rebar_new_dia_mm=rebar_new_dia_mm,
        member_length_m=member_length_m,
        price_conc_yuan_per_m3=price_conc_yuan_per_m3,
        price_steel_yuan_per_kg=price_steel_yuan_per_kg,
        cover_new_mm=cover_new_mm,
        stirrup_dia_mm=stirrup_dia_mm,
        stirrup_spacing_mm=stirrup_spacing_mm,
        stirrup_legs=stirrup_legs,
    )

    a_old_mm2 = float(b0_mm * h0_mm)
    a_total_mm2 = float(b1_mm * h1_mm)
    a_new_mm2 = max(0.0, a_total_mm2 - a_old_mm2)

    fcd_old_mpa = fck_old_mpa / gamma_c
    fcd_new_mpa = fck_new_mpa / gamma_c
    fy_o, fy_n = _resolve_fy_old_new(fy_mpa, fy_old_mpa, fy_new_mpa)
    fyd_old_line = fy_o / gamma_s
    fyd_new_line = fy_n / gamma_s
    fyd_mpa_stirrup = fyd_new_line

    as_old_mm2 = area_rebar_mm2(rebar_old_count, rebar_old_dia_mm)
    as_new_mm2 = mats["as_new_mm2"]
    as_total_mm2 = float(as_old_mm2 + as_new_mm2)
    fyd_mpa = fyd_old_line
    if as_total_mm2 > 0:
        fyd_mpa = float((fyd_old_line * as_old_mm2 + fyd_new_line * as_new_mm2) / as_total_mm2)

    calc_steps.append(
        _step(
            title=cur_t["strength"],
            formula=r"f_{cd} = \frac{f_{ck}}{\gamma_c}, \quad f_{yd,i} = \frac{f_{y,i}}{\gamma_s}",
            substitution=f"f_{{cd,old}}=\\frac{{{_fmt(fck_old_mpa,3)}}}{{{_fmt(gamma_c,3)}}}, \\quad f_{{cd,new}}=\\frac{{{_fmt(fck_new_mpa,3)}}}{{{_fmt(gamma_c,3)}}}, \\quad f_{{y,old}}={_fmt(fy_o,1)}, \\quad f_{{y,new}}={_fmt(fy_n,1)}",
            result=f"f_{{cd,old}}={_fmt(fcd_old_mpa,3)}, \\quad f_{{cd,new}}={_fmt(fcd_new_mpa,3)}, \\quad f_{{yd,old}}={_fmt(fyd_old_line,3)}, \\quad f_{{yd,new}}={_fmt(fyd_new_line,3)}",
            unit="MPa",
        )
    )
    calc_steps.append(
        _step(
            title=cur_t["rebar_area"],
            formula=r"A_s = n \cdot \frac{\pi \cdot d^2}{4}",
            substitution=f"A_{{s,old}}={rebar_old_count} \\cdot \\frac{{\\pi \\cdot {_fmt(rebar_old_dia_mm,1)}^2}}{{4}}, \\quad A_{{s,new}}={rebar_new_count} \\cdot \\frac{{\\pi \\cdot {_fmt(rebar_new_dia_mm,1)}^2}}{{4}}",
            result=f"A_{{s,old}}={_fmt(as_old_mm2,1)}, \\quad A_{{s,new}}={_fmt(as_new_mm2,1)}, \\quad A_{{s,total}}={_fmt(as_total_mm2,1)}",
            unit="mm^2",
        )
    )
    calc_steps.append(
        _step(
            title=cur_t["materials"],
            formula=r"V_{add} = \Delta A \cdot L, \quad m_s = A_{s,new} \cdot L \cdot \rho",
            substitution=f"V_{{add}}={_fmt(mats['add_conc_m3'],6)}, \\quad m_s={_fmt(mats['add_steel_kg'],3)}, \\quad p_c={_fmt(price_conc_yuan_per_m3,2)}, \\quad p_s={_fmt(price_steel_yuan_per_kg,2)}",
            result=_fmt(mats["cost_total_yuan"],2),
            unit="元" if lang == "zh" else "CNY",
        )
    )

    t_top_mm = (h1_mm - h0_mm) / 2.0
    d_old_mm = t_top_mm + (h0_mm - cover_old_mm - stirrup_dia_mm - rebar_old_dia_mm / 2.0)
    d_new_mm = h1_mm - cover_new_mm - stirrup_dia_mm - rebar_new_dia_mm / 2.0
    d_eff_mm = d_new_mm if as_new_mm2 > 0 else d_old_mm

    out: dict = {
        "calc_method": calc_method,
        "as_old_mm2": float(as_old_mm2),
        "as_new_mm2": float(as_new_mm2),
        "as_total_mm2": float(as_total_mm2),
        "d_old_mm": float(d_old_mm) if as_old_mm2 > 0 else None,
        "d_new_mm": float(d_new_mm) if as_new_mm2 > 0 else None,
        "fcd_old_mpa": float(fcd_old_mpa),
        "fcd_new_mpa": float(fcd_new_mpa),
        "fyd_mpa": float(fyd_mpa),
        "add_conc_m3": mats["add_conc_m3"],
        "add_steel_kg": mats["add_steel_kg"],
        "add_long_steel_kg": mats["add_long_steel_kg"],
        "add_stirrup_kg": mats["add_stirrup_kg"],
        "cost_total_yuan": mats["cost_total_yuan"],
        "calc_steps": calc_steps,
        "warnings": warnings,
    }

    if calc_method in {"bending_shear", "column_shear"}:
        if stirrup_spacing_mm <= 0:
            raise ValueError("箍筋间距必须为正数。")
        if stirrup_legs < 0:
            raise ValueError("箍筋肢数必须为非负数。")

        fck_eq_mpa = float(min(fck_old_mpa, fck_new_mpa))
        b_mm = float(b1_mm)
        d_mm = float(max(d_eff_mm, 1.0))

        vc_n = 0.17 * math.sqrt(fck_eq_mpa) * b_mm * d_mm
        asv_mm2 = float(stirrup_legs) * area_rebar_mm2(1, stirrup_dia_mm)
        vs_n = asv_mm2 * fyd_mpa_stirrup * d_mm / float(stirrup_spacing_mm)
        v_capacity_kn = float((vc_n + vs_n) / 1000.0)

        out["v_capacity_kn"] = v_capacity_kn
        calc_steps.append(
            _step(
                title=cur_t["shear"],
                formula=r"V_{Rd} = V_c + V_s, \quad V_c = 0.17 \cdot \sqrt{f_{ck}} \cdot b \cdot d, \quad V_s = \frac{A_{sv} \cdot f_{yd} \cdot d}{s}",
                substitution=f"b={_fmt(b_mm,1)}, \\quad d={_fmt(d_mm,1)}, \\quad f_{{ck}}={_fmt(fck_eq_mpa,2)}, \\quad A_{{sv}}={_fmt(asv_mm2,2)}, \\quad s={_fmt(stirrup_spacing_mm,1)}",
                result=_fmt(v_capacity_kn,2),
                unit="kN",
            )
        )

        if demand_v_kn is not None:
            out["utilization"] = float(demand_v_kn / v_capacity_kn) if v_capacity_kn > 0 else None
            out["utilization_note"] = r"u = \frac{V}{V_{Rd}}"
            calc_steps.append(
                _step(
                    title=cur_t["shear_check"],
                    formula=r"u = \frac{V}{V_{Rd}}",
                    substitution=f"V={_fmt(demand_v_kn,2)}, \\quad V_{{Rd}}={_fmt(v_capacity_kn,2)}",
                    result=_fmt(out["utilization"],3),
                    unit="-",
                )
            )

        return out

    if calc_method == "axial_compression":
        n_c_n = (fcd_old_mpa * a_old_mm2) + (fcd_new_mpa * a_new_mm2)
        n_s_n = fyd_old_line * as_old_mm2 + fyd_new_line * as_new_mm2
        n_capacity_kn = float((n_c_n + n_s_n) / 1000.0)
        out["n_capacity_kn"] = n_capacity_kn
        calc_steps.append(
            _step(
                title=cur_t["axial"],
                formula=r"N_{Rd} = f_{cd,old} \cdot A_{old} + f_{cd,new} \cdot A_{new} + f_{yd} \cdot A_s",
                substitution=f"A_{{old}}={_fmt(a_old_mm2,0)}, \\quad A_{{new}}={_fmt(a_new_mm2,0)}, \\quad A_s={_fmt(as_total_mm2,1)}",
                result=_fmt(n_capacity_kn,2),
                unit="kN",
            )
        )

        if demand_n_kn is not None:
            out["utilization"] = float(demand_n_kn / n_capacity_kn) if n_capacity_kn > 0 else None
            out["utilization_note"] = r"u = \frac{N}{N_{Rd}}"
            calc_steps.append(
                _step(
                    title=cur_t["axial_check"],
                    formula=r"u = \frac{N}{N_{Rd}}",
                    substitution=f"N={_fmt(demand_n_kn,2)}, \\quad N_{{Rd}}={_fmt(n_capacity_kn,2)}",
                    result=_fmt(out["utilization"],3),
                    unit="-",
                )
            )

        return out

    if calc_method == "axial_ratio":
        if demand_n_kn is None:
            warnings.append("未提供内力 N(kN)，仅返回承载力等效轴压比基准。" if lang == "zh" else "N(kN) not provided, returning only axial ratio baseline.")
            out["axial_ratio"] = None
            out["utilization_note"] = "请输入 N(kN) 以计算轴压比" if lang == "zh" else "Please input N(kN)"
            return out

        denom_n = (fcd_old_mpa * a_old_mm2) + (fcd_new_mpa * a_new_mm2)
        out["axial_ratio"] = float((demand_n_kn * 1000.0) / denom_n) if denom_n > 0 else None
        out["utilization_note"] = r"n = \frac{N}{f_{cd,old} \cdot A_{old} + f_{cd,new} \cdot A_{new}}"
        calc_steps.append(
            _step(
                title=cur_t["axial_ratio"],
                formula=r"n = \frac{N}{f_{cd,old} \cdot A_{old} + f_{cd,new} \cdot A_{new}}",
                substitution=f"N={_fmt(demand_n_kn,2)} \\text{{ kN}}, \\quad A_{{old}}={_fmt(a_old_mm2,0)}, \\quad A_{{new}}={_fmt(a_new_mm2,0)}",
                result=_fmt(out["axial_ratio"],4),
                unit="-",
            )
        )
        return out

    if calc_method == "shear_wall":
        t_mm = float(wall_thickness_mm if wall_thickness_mm is not None else b1_mm)
        lw_mm = float(wall_length_mm if wall_length_mm is not None else h1_mm)
        if t_mm <= 0 or lw_mm <= 0:
            raise ValueError("剪力墙厚度与墙肢长度必须为正数。" if lang == "zh" else "Wall thickness and length must be positive.")

        fck_eq_mpa = float(min(fck_old_mpa, fck_new_mpa))
        d_mm = 0.8 * lw_mm
        vc_n = 0.20 * math.sqrt(fck_eq_mpa) * t_mm * d_mm
        v_capacity_kn = float(vc_n / 1000.0)
        out["v_capacity_kn"] = v_capacity_kn
        calc_steps.append(
            _step(
                title=cur_t["wall_shear"],
                formula=r"V_{Rd} = 0.20 \cdot \sqrt{f_{ck}} \cdot t \cdot d, \quad d \approx 0.8 \cdot l_w",
                substitution=f"f_{{ck}}={_fmt(fck_eq_mpa,2)}, \\quad t={_fmt(t_mm,1)}, \\quad l_w={_fmt(lw_mm,1)}, \\quad d={_fmt(d_mm,1)}",
                result=_fmt(v_capacity_kn,2),
                unit="kN",
            )
        )

        if demand_v_kn is not None:
            out["utilization"] = float(demand_v_kn / v_capacity_kn) if v_capacity_kn > 0 else None
            out["utilization_note"] = r"u = \frac{V}{V_{Rd}}"
            calc_steps.append(
                _step(
                    title=cur_t["shear_check"],
                    formula=r"u = \frac{V}{V_{Rd}}",
                    substitution=f"V={_fmt(demand_v_kn,2)}, \\quad V_{{Rd}}={_fmt(v_capacity_kn,2)}",
                    result=_fmt(out["utilization"],3),
                    unit="-",
                )
            )
        else:
            out["utilization_note"] = "墙肢受剪承载力（简化）" if lang == "zh" else "Wall shear capacity (simplified)"

        return out

    if calc_method == "eccentric_compression":
        warnings.append("偏心受压采用简化校核：utilization=max(N/N_Rd, M/M_Rd)。" if lang == "zh" else "Eccentric compression using simplified check: utilization=max(N/N_Rd, M/M_Rd).")
        n_c_n = (fcd_old_mpa * a_old_mm2) + (fcd_new_mpa * a_new_mm2)
        n_s_n = fyd_old_line * as_old_mm2 + fyd_new_line * as_new_mm2
        n_capacity_kn = float((n_c_n + n_s_n) / 1000.0)
        out["n_capacity_kn"] = n_capacity_kn
        calc_steps.append(
            _step(
                title=cur_t["ecc_axial"],
                formula=r"N_{Rd} = f_{cd,old} \cdot A_{old} + f_{cd,new} \cdot A_{new} + f_{yd} \cdot A_s",
                substitution=f"A_{{old}}={_fmt(a_old_mm2,0)}, \\quad A_{{new}}={_fmt(a_new_mm2,0)}, \\quad A_s={_fmt(as_total_mm2,1)}",
                result=_fmt(n_capacity_kn,2),
                unit="kN",
            )
        )

        try:
            bend = calc_jacket_bending_capacity_gb_style(
                b0_mm=b0_mm,
                h0_mm=h0_mm,
                b1_mm=b1_mm,
                h1_mm=h1_mm,
                fck_old_mpa=fck_old_mpa,
                fck_new_mpa=fck_new_mpa,
                cover_old_mm=cover_old_mm,
                cover_new_mm=cover_new_mm,
                stirrup_dia_mm=stirrup_dia_mm,
                stirrup_spacing_mm=stirrup_spacing_mm,
                stirrup_legs=stirrup_legs,
                rebar_old_count=rebar_old_count,
                rebar_old_dia_mm=rebar_old_dia_mm,
                rebar_new_count=rebar_new_count,
                rebar_new_dia_mm=rebar_new_dia_mm,
                member_length_m=member_length_m,
                price_conc_yuan_per_m3=price_conc_yuan_per_m3,
                price_steel_yuan_per_kg=price_steel_yuan_per_kg,
                lang=lang,
                fy_mpa=fy_mpa,
                fy_old_mpa=fy_old_mpa,
                fy_new_mpa=fy_new_mpa,
                gamma_s=gamma_s,
                gamma_c=gamma_c,
                alpha1=alpha1,
                beta1=beta1,
            )
            out["m_capacity_knm"] = float(bend["m_capacity_knm"])
            calc_steps.append(
                _step(
                    title=cur_t["ecc_bending"],
                    formula=r"M_{Rd}",
                    substitution=None,
                    result=_fmt(out["m_capacity_knm"],2),
                    unit=r"kN \cdot m",
                )
            )
        except Exception as exc:
            warnings.append(f"受弯承载力计算失败，偏心受压仅返回 N_Rd：{exc}" if lang == "zh" else f"Bending capacity calculation failed, eccentric check only returns N_Rd: {exc}")
            out["m_capacity_knm"] = None

        if demand_n_kn is None and demand_m_knm is None:
            out["utilization_note"] = "请输入 N 与/或 M 以进行校核" if lang == "zh" else "Please input N and/or M"
            return out

        ratios: list[float] = []
        if demand_n_kn is not None and n_capacity_kn > 0:
            ratios.append(float(demand_n_kn / n_capacity_kn))
        if demand_m_knm is not None and out["m_capacity_knm"] and out["m_capacity_knm"] > 0:
            ratios.append(float(demand_m_knm / float(out["m_capacity_knm"])))
        out["utilization"] = max(ratios) if ratios else None
        out["utilization_note"] = r"u = \max(\frac{N}{N_{Rd}}, \frac{M}{M_{Rd}})"
        if out["utilization"] is not None:
            calc_steps.append(
                _step(
                    title=cur_t["ecc_check"],
                    formula=r"u = \max(\frac{N}{N_{Rd}}, \frac{M}{M_{Rd}})",
                    substitution=f"N={_fmt(demand_n_kn,2)}, \\quad M={_fmt(demand_m_knm,2)}, \\quad N_{{Rd}}={_fmt(n_capacity_kn,2)}, \\quad M_{{Rd}}={_fmt(out['m_capacity_knm'],2)}",
                    result=_fmt(out["utilization"],3),
                    unit="-",
                )
            )
        return out

    raise ValueError(f"不支持的 calc_method: {calc_method}")
