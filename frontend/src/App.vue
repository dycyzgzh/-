<template>
  <div class="page">
    <div class="stickyTop">
      <div class="header">
        <h2>{{ cur.title }}</h2>
        <button type="button" class="langBtn" @click="toggleLang">{{ cur.langSwitch }}</button>
      </div>
      <div class="topActions">
        <button type="button" class="btnAux" @click="openAllPanels">{{ cur.expandAll }}</button>
        <button type="button" class="btnAux" @click="closeAllPanels">{{ cur.collapseAll }}</button>
        <span class="toolbarSep" aria-hidden="true" />
        <button type="button" class="btnAux" @click="fillExample">{{ cur.example }}</button>
        <button type="button" class="btnAux" @click="resetForm">{{ cur.clear }}</button>
        <span class="toolbarSep" aria-hidden="true" />
        <button
          type="button"
          class="btnAux btnAuxToggle"
          :class="{ 'btnAuxToggle--on': advancedFeaturesEnabled }"
          :aria-pressed="advancedFeaturesEnabled"
          @click="toggleAdvancedFeatures"
        >
          {{ advancedFeaturesEnabled ? cur.moreFeaturesActive : cur.moreFeatures }}
        </button>
      </div>
      <div class="modeBar">
        <div class="segmented modeSegmented" role="group" :aria-label="cur.sectionModeLabel">
          <label class="segItem">
            <input v-model="form.section_mode" type="radio" value="design" />
            <span>{{ cur.sectionDesign }}</span>
          </label>
          <label class="segItem">
            <input v-model="form.section_mode" type="radio" value="verify" />
            <span>{{ cur.sectionVerify }}</span>
          </label>
        </div>
        <div class="modeHint mutedText">{{ form.section_mode === "verify" ? cur.verifyModeHint : cur.designModeHint }}</div>
      </div>
    </div>

    <div class="grid">
      <details ref="methodDetails" class="card details panel" open @toggle="syncPanelState('method', $event)">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.calcMethod }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ curLang === 'zh' ? '点击收起/展开' : 'Click to toggle' }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent">
        <div class="row">
          <label>{{ cur.methodType }}</label>
          <div class="field">
            <select v-model="form.calc_method" class="select">
              <option value="bending_normal">{{ cur.options.bending_normal }}</option>
              <option value="bending_shear">{{ cur.options.bending_shear }}</option>
              <option value="axial_compression">{{ cur.options.axial_compression }}</option>
              <option value="eccentric_compression">{{ cur.options.eccentric_compression }}</option>
              <option value="column_shear">{{ cur.options.column_shear }}</option>
              <option value="axial_ratio">{{ cur.options.axial_ratio }}</option>
              <option value="shear_wall">{{ cur.options.shear_wall }}</option>
            </select>
            <div class="help mutedText">{{ methodHint }}</div>
          </div>
        </div>

        <template v-if="advancedFeaturesEnabled">
        <div class="row">
          <label>{{ cur.locationClimate }}</label>
          <div class="field">
            <div class="segmented" role="group" :aria-label="cur.locationClimate">
              <label class="segItem">
                <input v-model="form.climate_source" type="radio" value="province" />
                <span>{{ cur.byProvince }}</span>
              </label>
              <label class="segItem">
                <input v-model="form.climate_source" type="radio" value="climate" />
                <span>{{ cur.byClimateZone }}</span>
              </label>
            </div>
            <div class="help mutedText">{{ cur.climateXorHint }}</div>
          </div>
        </div>

        <div v-if="form.climate_source === 'province'" class="row">
          <label>{{ cur.province }}</label>
          <div class="field">
            <select v-model="form.province" class="select">
              <option v-for="p in provinces" :key="p" :value="p">{{ cur.provinces[p] || p }}</option>
            </select>
            <div class="help mutedText">{{ cur.climateHint }}</div>
          </div>
        </div>

        <div v-else class="row">
          <label>{{ cur.climateZone }}</label>
          <div class="field">
            <select v-model="form.climate_type_direct" class="select">
              <option v-for="z in climateZoneZhKeys" :key="z" :value="z">{{ climateZoneLabel(z) }}</option>
            </select>
            <div class="help mutedText">{{ cur.climateZoneHint }}</div>
          </div>
        </div>
        </template>

        <div v-if="showAnyDemand" class="divider" />
        <h4 v-if="showAnyDemand && form.section_mode === 'verify'" class="sectionSubheading">{{ cur.effectsTitle }}</h4>

        <div v-if="showDemandN" class="row">
          <label>{{ cur.internalForce }} <span v-math="'N \ (kN)'"></span></label>
          <div class="field">
            <input
              v-model.number="form.demand_n_kn"
              type="number"
              step="1"
              inputmode="decimal"
              :class="{ invalid: !!errors.demand_n_kn }"
            />
            <div v-if="errors.demand_n_kn" class="help errorText">{{ errors.demand_n_kn }}</div>
            <div v-else class="help mutedText">{{ curLang === 'zh' ? '用于轴压/偏心/轴压比校核' : 'For axial/eccentric/ratio check' }}</div>
          </div>
        </div>
        <div v-if="showDemandM" class="row">
          <label>{{ cur.internalForce }} <span v-math="'M \ (kN \cdot m)'"></span></label>
          <div class="field">
            <input
              v-model.number="form.demand_m_knm"
              type="number"
              step="0.1"
              inputmode="decimal"
              :class="{ invalid: !!errors.demand_m_knm }"
            />
            <div v-if="errors.demand_m_knm" class="help errorText">{{ errors.demand_m_knm }}</div>
            <div v-else class="help mutedText">
              {{
                form.section_mode === "verify"
                  ? cur.demandMVerifyHint
                  : form.calc_method === "bending_normal"
                    ? cur.demandMBendingHint
                    : curLang === 'zh'
                      ? '用于偏心受压校核'
                      : 'For eccentric compression check'
              }}
            </div>
          </div>
        </div>
        <div v-if="showDemandV" class="row">
          <label>{{ cur.internalForce }} <span v-math="'V \ (kN)'"></span></label>
          <div class="field">
            <input
              v-model.number="form.demand_v_kn"
              type="number"
              step="1"
              inputmode="decimal"
              :class="{ invalid: !!errors.demand_v_kn }"
            />
            <div v-if="errors.demand_v_kn" class="help errorText">{{ errors.demand_v_kn }}</div>
            <div v-else class="help mutedText">{{ curLang === 'zh' ? '用于受剪校核' : 'For shear check' }}</div>
          </div>
        </div>

        <div v-if="form.calc_method === 'shear_wall'" class="divider" />

        <div v-if="form.calc_method === 'shear_wall'" class="row">
          <label>{{ cur.wallThickness }} <span v-math="'t \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.wall_thickness_mm" type="number" step="1" inputmode="decimal" />
            <div class="help mutedText">{{ curLang === 'zh' ? '不填则默认取' : 'Default is' }} <span v-math="'b_1'"></span></div>
          </div>
        </div>
        <div v-if="form.calc_method === 'shear_wall'" class="row">
          <label>{{ cur.wallLength }} <span v-math="'l_w \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.wall_length_mm" type="number" step="1" inputmode="decimal" />
            <div class="help mutedText">{{ curLang === 'zh' ? '不填则默认取' : 'Default is' }} <span v-math="'h_1'"></span></div>
          </div>
        </div>
        </div>
      </details>
      <details ref="geoDetails" class="card details panel" open @toggle="syncPanelState('geo', $event)">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.geoAndMaterial }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ curLang === 'zh' ? '点击收起/展开' : 'Click to toggle' }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent">
        <div class="row">
          <label>{{ cur.originalWidth }} <span v-math="'b_0'"></span></label>
          <div class="field">
            <input v-model.number="form.b0_mm" :class="{ invalid: !!errors.b0_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.b0_mm" class="help errorText">{{ errors.b0_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.originalHeight }} <span v-math="'h_0'"></span></label>
          <div class="field">
            <input v-model.number="form.h0_mm" :class="{ invalid: !!errors.h0_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.h0_mm" class="help errorText">{{ errors.h0_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.newWidth }} <span v-math="'b_1'"></span></label>
          <div class="field">
            <input v-model.number="form.b1_mm" :class="{ invalid: !!errors.b1_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.b1_mm" class="help errorText">{{ errors.b1_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.newHeight }} <span v-math="'h_1'"></span></label>
          <div class="field">
            <input v-model.number="form.h1_mm" :class="{ invalid: !!errors.h1_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.h1_mm" class="help errorText">{{ errors.h1_mm }}</div>
          </div>
        </div>

        <div class="divider" />

        <div class="row">
          <label>{{ cur.concGradeOld }}</label>
          <div class="field">
            <select v-model="form.conc_grade_old" class="select">
              <option v-for="g in concGrades" :key="'o-' + g.key" :value="g.key">{{ g.key }}</option>
            </select>
            <div class="help mutedText">{{ cur.concFckHint }} <span v-math="'f_{ck}'"></span> = {{ form.fck_old_mpa }} MPa（{{ cur.gb50010Hint }}）</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.concGradeNew }}</label>
          <div class="field">
            <select v-model="form.conc_grade_new" class="select">
              <option v-for="g in concGrades" :key="'n-' + g.key" :value="g.key">{{ g.key }}</option>
            </select>
            <div class="help mutedText">{{ cur.concFckHint }} <span v-math="'f_{ck}'"></span> = {{ form.fck_new_mpa }} MPa（{{ cur.gb50010Hint }}）</div>
          </div>
        </div>
        </div>
      </details>

      <details ref="steelDetails" class="card details panel" open @toggle="syncPanelState('steel', $event)">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.steelAndStructure }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ curLang === 'zh' ? '点击收起/展开' : 'Click to toggle' }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent">
        <div class="row">
          <label>{{ cur.originalSteelCount }}</label>
          <div class="field">
            <div class="stepper">
              <button class="stepBtn" @click.prevent="incOldCount(-1)" :aria-label="curLang === 'zh' ? '减少原纵筋数量' : 'Decrease orig. rebar count'">-</button>
              <input v-model.number="form.rebar_old.count" :class="{ invalid: !!errors.rebar_old_count }" type="number" min="0" step="1" inputmode="numeric" />
              <button class="stepBtn" @click.prevent="incOldCount(1)" :aria-label="curLang === 'zh' ? '增加原纵筋数量' : 'Increase orig. rebar count'">+</button>
            </div>
            <div v-if="errors.rebar_old_count" class="help errorText">{{ errors.rebar_old_count }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.originalSteelDia }} <span v-math="'d_{old} \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.rebar_old.dia_mm" :class="{ invalid: !!errors.rebar_old_dia_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.rebar_old_dia_mm" class="help errorText">{{ errors.rebar_old_dia_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.newSteelCount }}</label>
          <div class="field">
            <div class="stepper">
              <button class="stepBtn" @click.prevent="incNewCount(-1)" :aria-label="curLang === 'zh' ? '减少新增纵筋数量' : 'Decrease new rebar count'">-</button>
              <input v-model.number="form.rebar_new.count" :class="{ invalid: !!errors.rebar_new_count }" type="number" min="0" step="1" inputmode="numeric" />
              <button class="stepBtn" @click.prevent="incNewCount(1)" :aria-label="curLang === 'zh' ? '增加新增纵筋数量' : 'Increase new rebar count'">+</button>
            </div>
            <div v-if="errors.rebar_new_count" class="help errorText">{{ errors.rebar_new_count }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.newSteelDia }} <span v-math="'d_{new} \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.rebar_new.dia_mm" :class="{ invalid: !!errors.rebar_new_dia_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.rebar_new_dia_mm" class="help errorText">{{ errors.rebar_new_dia_mm }}</div>
          </div>
        </div>

        <div class="row">
          <label>{{ cur.rebarGradeOld }}</label>
          <div class="field">
            <select v-model="form.rebar_grade_old" class="select">
              <option v-for="r in rebarGrades" :key="'ro-' + r.key" :value="r.key">{{ curLang === "zh" ? r.labelZh : r.labelEn }}</option>
            </select>
            <div class="help mutedText"><span v-math="'f_{y,old}'"></span> = {{ form.coeff.fy_old_mpa }} MPa</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.rebarGradeNew }}</label>
          <div class="field">
            <select v-model="form.rebar_grade_new" class="select">
              <option v-for="r in rebarGrades" :key="'rn-' + r.key" :value="r.key">{{ curLang === "zh" ? r.labelZh : r.labelEn }}</option>
            </select>
            <div class="help mutedText"><span v-math="'f_{y,new}'"></span> = {{ form.coeff.fy_new_mpa }} MPa</div>
          </div>
        </div>

        <div class="divider" />

        <div class="row">
          <label>{{ cur.originalCover }} <span v-math="'c_{old} \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.cover_old_mm" :class="{ invalid: !!errors.cover_old_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.cover_old_mm" class="help errorText">{{ errors.cover_old_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.newCover }} <span v-math="'c_{new} \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.cover_new_mm" :class="{ invalid: !!errors.cover_new_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.cover_new_mm" class="help errorText">{{ errors.cover_new_mm }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.stirrupDia }} <span v-math="'d_{sv} \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.stirrup_dia_mm" :class="{ invalid: !!errors.stirrup_dia_mm }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.stirrup_dia_mm" class="help errorText">{{ errors.stirrup_dia_mm }}</div>
          </div>
        </div>

        <div v-if="showShearParams" class="divider" />

        <div v-if="showShearParams" class="row">
          <label>{{ cur.stirrupSpacing }} <span v-math="'s \ (mm)'"></span></label>
          <div class="field">
            <input v-model.number="form.stirrup_spacing_mm" :class="{ invalid: !!errors.stirrup_spacing_mm }" type="number" min="1" step="5" inputmode="decimal" />
            <div v-if="errors.stirrup_spacing_mm" class="help errorText">{{ errors.stirrup_spacing_mm }}</div>
          </div>
        </div>
        <div v-if="showShearParams" class="row">
          <label>{{ cur.stirrupLegs }}</label>
          <div class="field">
            <input v-model.number="form.stirrup_legs" :class="{ invalid: !!errors.stirrup_legs }" type="number" min="0" step="1" inputmode="numeric" />
            <div v-if="errors.stirrup_legs" class="help errorText">{{ errors.stirrup_legs }}</div>
          </div>
        </div>
        </div>
      </details>

      <details ref="costDetails" class="card details panel" open @toggle="syncPanelState('cost', $event)">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.costAndUnit }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ curLang === 'zh' ? '点击收起/展开' : 'Click to toggle' }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent">
        <div class="row">
          <label>{{ cur.memberLength }} L (m)</label>
          <div class="field">
            <input v-model.number="form.member_length_m" :class="{ invalid: !!errors.member_length_m }" type="number" min="0" step="0.1" inputmode="decimal" />
            <div v-if="errors.member_length_m" class="help errorText">{{ errors.member_length_m }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.concPrice }}</label>
          <div class="field">
            <input v-model.number="form.price_conc_yuan_per_m3" :class="{ invalid: !!errors.price_conc_yuan_per_m3 }" type="number" min="0" step="1" inputmode="decimal" />
            <div v-if="errors.price_conc_yuan_per_m3" class="help errorText">{{ errors.price_conc_yuan_per_m3 }}</div>
          </div>
        </div>
        <div class="row">
          <label>{{ cur.steelPrice }}</label>
          <div class="field">
            <input v-model.number="form.price_steel_yuan_per_kg" :class="{ invalid: !!errors.price_steel_yuan_per_kg }" type="number" min="0" step="0.01" inputmode="decimal" />
            <div v-if="errors.price_steel_yuan_per_kg" class="help errorText">{{ errors.price_steel_yuan_per_kg }}</div>
          </div>
        </div>
        </div>
      </details>

      <details ref="coeffDetails" class="card details panel" @toggle="syncPanelState('coeff', $event)">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.coefficients }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ curLang === 'zh' ? '点击收起/展开' : 'Click to toggle' }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent panelContent--coeff">
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'f_y'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.fy }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.fy_mpa" :class="{ invalid: !!errors.fy_mpa }" type="number" min="0" step="10" inputmode="decimal" />
            <div v-if="errors.fy_mpa" class="help errorText">{{ errors.fy_mpa }}</div>
            <div v-else class="help mutedText">{{ cur.coeffUnits.fy }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'\\gamma_s'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.gamma_s }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.gamma_s" :class="{ invalid: !!errors.gamma_s }" type="number" min="0" step="0.01" inputmode="decimal" />
            <div v-if="errors.gamma_s" class="help errorText">{{ errors.gamma_s }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'\\gamma_c'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.gamma_c }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.gamma_c" :class="{ invalid: !!errors.gamma_c }" type="number" min="0" step="0.01" inputmode="decimal" />
            <div v-if="errors.gamma_c" class="help errorText">{{ errors.gamma_c }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'\\alpha_1'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.alpha1 }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.alpha1" :class="{ invalid: !!errors.alpha1 }" type="number" min="0" step="0.01" inputmode="decimal" />
            <div v-if="errors.alpha1" class="help errorText">{{ errors.alpha1 }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'\\beta_1'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.beta1 }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.beta1" :class="{ invalid: !!errors.beta1 }" type="number" min="0" step="0.01" inputmode="decimal" />
            <div v-if="errors.beta1" class="help errorText">{{ errors.beta1 }}</div>
          </div>
        </div>

        <div class="divider" />
        <h4 class="coeffSubheading sectionHeading">{{ cur.carbonFactors }}</h4>

        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'EF_{conc,prod}'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.ef_conc_prod }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.ef_conc_prod" type="number" step="1" inputmode="decimal" />
            <div class="help mutedText">{{ cur.coeffUnits.ef_conc_prod }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'EF_{steel,prod}'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.ef_steel_prod }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.ef_steel_prod" type="number" step="0.1" inputmode="decimal" />
            <div class="help mutedText">{{ cur.coeffUnits.ef_steel_prod }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'EF_{conc,eol}'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.ef_conc_eol }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.ef_conc_eol" type="number" step="1" inputmode="decimal" />
            <div class="help mutedText">{{ cur.coeffUnits.ef_conc_eol }}</div>
          </div>
        </div>
        <div class="row row--coeff">
          <label class="coeffLabel">
            <span class="coeffSymbol" v-math="'EF_{steel,eol}'"></span>
            <span class="labelAnnot">{{ cur.coeffHints.ef_steel_eol }}</span>
          </label>
          <div class="field">
            <input v-model.number="form.coeff.ef_steel_eol" type="number" step="0.01" inputmode="decimal" />
            <div class="help mutedText">{{ cur.coeffUnits.ef_steel_eol }}</div>
          </div>
        </div>
        </div>
      </details>
    </div>

    <div class="actions ctaBar">
      <button type="button" class="btnPrimary" @click="submit" :disabled="loading || hasErrors" :aria-busy="loading">
        <span v-if="loading" class="btnSpinner" aria-hidden="true" />
        {{ loading ? cur.calculating : cur.calculate }}
      </button>
      <span v-if="error" class="error" role="alert">{{ error }}</span>
    </div>

    <section v-if="result" ref="resultSection" class="card resultsCard">
      <h3 class="resultsTitle">{{ cur.results }}</h3>
      <div v-if="verifyVerdict" class="verifyBanner" :class="'verifyBanner--' + verifyVerdict.kind">
        <div class="verifyBannerTitle">{{ verifyVerdict.title }}</div>
        <div v-if="verifyVerdict.detail" class="verifyBannerDetail">{{ verifyVerdict.detail }}</div>
      </div>
      <div class="kpiGrid">
        <div class="kpiCard kpiCard--hero">
          <div class="kpiLabel" v-math="primaryLabel"></div>
          <div class="kpiValue kpiValue--xl">{{ fmt(primaryValue, primaryDigits) }}</div>
          <div class="kpiUnit" v-math="primaryUnit"></div>
        </div>
        <div class="kpiCard kpiCard--conc">
          <div class="kpiLabel">{{ cur.newConcVol }}</div>
          <div class="kpiValue kpiValue--lg">{{ result.add_conc_m3.toFixed(6) }}</div>
          <div class="kpiUnit">m³</div>
        </div>
        <div class="kpiCard kpiCard--steel">
          <div class="kpiLabel">{{ cur.newSteelWeight }}</div>
          <div class="kpiValue kpiValue--lg">{{ result.add_steel_kg.toFixed(3) }}</div>
          <div class="kpiUnit">kg</div>
        </div>
        <div class="kpiCard kpiCard--cost">
          <div class="kpiLabel">{{ cur.totalCost }}</div>
          <div class="kpiValue kpiValue--lg">{{ result.cost_total_yuan.toFixed(2) }}</div>
          <div class="kpiUnit">{{ curLang === 'zh' ? '元' : 'CNY' }}</div>
        </div>
      </div>

      <div class="kpiGrid kpiGridFollow">
        <div v-if="advancedFeaturesEnabled" class="kpiCard kpiCard--sub">
          <div class="kpiLabel">{{ cur.climateType }} ({{ climateLocationLabel }})</div>
          <div class="kpiValue kpiValueSecondary">{{ displayClimateType }}</div>
          <div class="kpiUnit">{{ curLang === 'zh' ? '地区气候' : 'Climate' }}</div>
        </div>
        <div class="kpiCard kpiCard--sub">
          <div class="kpiLabel">{{ cur.carbonProd }}</div>
          <div class="kpiValue kpiValueSecondary accentTeal">{{ result.carbon_emission_production_kg.toFixed(2) }}</div>
          <div class="kpiUnit" v-math="'kg \ CO_2e'"></div>
        </div>
        <div class="kpiCard kpiCard--sub">
          <div class="kpiLabel">{{ cur.carbonEol }}</div>
          <div class="kpiValue kpiValueSecondary accentSlate">{{ result.carbon_emission_end_of_life_kg.toFixed(2) }}</div>
          <div class="kpiUnit" v-math="'kg \ CO_2e'"></div>
        </div>
        <div class="kpiCard kpiCard--sub">
          <div class="kpiLabel">{{ cur.carbonTotal }}</div>
          <div class="kpiValue kpiValueSecondary accentViolet">{{ result.carbon_emission_total_kg.toFixed(2) }}</div>
          <div class="kpiUnit" v-math="'kg \ CO_2e'"></div>
        </div>
      </div>

      <div v-if="advancedFeaturesEnabled && displaySuggestions.length" class="card suggestionsBox">
        <h4 class="suggestionsHeading">{{ cur.suggestionsTitle.replace('{climate}', displayClimateType) }}</h4>
        <ul class="suggestionsList">
          <li v-for="(s, idx) in displaySuggestions" :key="idx" class="suggestionsItem">{{ s }}</li>
        </ul>
      </div>

      <div v-if="result.utilization != null" class="checkBar">
        <div class="checkLeft">
          <div class="checkTitle">{{ cur.check }}</div>
          <div class="checkNote">
            <span v-if="isMathNote(result.utilization_note)" v-math="result.utilization_note"></span>
            <span v-else-if="result.utilization_note">{{ result.utilization_note }}</span>
          </div>
        </div>
        <div class="checkRight">
          <div class="checkValue">u = {{ fmt(result.utilization, 3) }}</div>
        </div>
      </div>

      <h4 class="midValuesHeading sectionHeading">{{ cur.midValues }}</h4>
      <div class="midGrid">
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'x'"></div>
            <div class="midAnnot">{{ cur.midHints.x }}</div>
          </div>
          <div class="midVal">{{ fmt(result.x_mm, 2) }}</div>
          <div class="midUnit">mm</div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'a'"></div>
            <div class="midAnnot">{{ cur.midHints.a }}</div>
          </div>
          <div class="midVal">{{ fmt(result.a_mm, 2) }}</div>
          <div class="midUnit">mm</div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'y_c'"></div>
            <div class="midAnnot">{{ cur.midHints.y_c }}</div>
          </div>
          <div class="midVal">{{ fmt(result.yc_mm, 2) }}</div>
          <div class="midUnit">mm</div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'scale'"></div>
            <div class="midAnnot">{{ cur.midHints.scale }}</div>
          </div>
          <div class="midVal">{{ fmt(result.steel_scale, 3) }}</div>
          <div class="midUnit">-</div>
        </div>

        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'A_{s,old}'"></div>
            <div class="midAnnot">{{ cur.midHints.as_old }}</div>
          </div>
          <div class="midVal">{{ fmt(result.as_old_mm2, 1) }}</div>
          <div class="midUnit" v-math="'mm^2'"></div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'A_{s,new}'"></div>
            <div class="midAnnot">{{ cur.midHints.as_new }}</div>
          </div>
          <div class="midVal">{{ fmt(result.as_new_mm2, 1) }}</div>
          <div class="midUnit" v-math="'mm^2'"></div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'A_{s,total}'"></div>
            <div class="midAnnot">{{ cur.midHints.as_total }}</div>
          </div>
          <div class="midVal">{{ fmt(result.as_total_mm2, 1) }}</div>
          <div class="midUnit" v-math="'mm^2'"></div>
        </div>

        <div v-if="result.d_old_mm != null" class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'d_{old}'"></div>
            <div class="midAnnot">{{ cur.midHints.d_old }}</div>
          </div>
          <div class="midVal">{{ fmt(result.d_old_mm, 1) }}</div>
          <div class="midUnit">mm</div>
        </div>
        <div v-if="result.d_new_mm != null" class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'d_{new}'"></div>
            <div class="midAnnot">{{ cur.midHints.d_new }}</div>
          </div>
          <div class="midVal">{{ fmt(result.d_new_mm, 1) }}</div>
          <div class="midUnit">mm</div>
        </div>

        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'f_{cd,old}'"></div>
            <div class="midAnnot">{{ cur.midHints.fcd_old }}</div>
          </div>
          <div class="midVal">{{ fmt(result.fcd_old_mpa, 2) }}</div>
          <div class="midUnit">MPa</div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'f_{cd,new}'"></div>
            <div class="midAnnot">{{ cur.midHints.fcd_new }}</div>
          </div>
          <div class="midVal">{{ fmt(result.fcd_new_mpa, 2) }}</div>
          <div class="midUnit">MPa</div>
        </div>
        <div class="midItem">
          <div class="midKeyCol">
            <div class="midKey" v-math="'f_{yd}'"></div>
            <div class="midAnnot">{{ cur.midHints.fyd }}</div>
          </div>
          <div class="midVal">{{ fmt(result.fyd_mpa, 2) }}</div>
          <div class="midUnit">MPa</div>
        </div>
      </div>

      <details v-if="result.calc_steps?.length" class="stepsDetails panel">
        <summary class="summary">
          <span class="summaryTitle">{{ cur.calcSteps }}</span>
          <span class="summaryRight">
            <span class="summaryHint">{{ result.calc_steps.length }} {{ cur.stepLabels.stepsCount }}</span>
            <span class="summaryChevron" aria-hidden="true" />
          </span>
        </summary>
        <div class="panelContent stepsBody">
          <div v-for="(s, idx) in result.calc_steps" :key="idx" class="stepItem">
            <div class="stepTitle">{{ idx + 1 }}. {{ localizedCalcStepTitle(s.title) }}</div>
            <div v-if="s.formula" class="stepLine">
              <span class="stepLabel">{{ cur.stepLabels.formula }}</span>
              <span class="stepText" v-math="s.formula"></span>
            </div>
            <div v-if="s.substitution" class="stepLine">
              <span class="stepLabel">{{ cur.stepLabels.subst }}</span>
              <span class="stepText" v-math="s.substitution"></span>
            </div>
            <div v-if="s.result" class="stepLine">
              <span class="stepLabel">{{ cur.stepLabels.result }}</span>
              <span class="stepText">
                <span v-math="s.result"></span>
                <span v-if="s.unit" v-math="localizedCalcStepUnit(s.unit)" class="stepUnitSuffix"></span>
              </span>
            </div>
            <div v-if="s.note" class="stepLine">
              <span class="stepLabel">{{ cur.stepLabels.note }}</span>
              <span class="stepText">{{ localizedCalcStepNote(s.note) }}</span>
            </div>
          </div>
        </div>
      </details>

      <div v-if="result.warnings?.length" class="warn">
        <div class="warnTitle">{{ cur.warnings }}</div>
        <ul>
          <li v-for="(w, idx) in result.warnings" :key="idx">{{ w }}</li>
        </ul>
      </div>

      <div v-if="form.calc_method === 'axial_ratio'" class="schemeLoading">{{ cur.axialRatioHint }}</div>

      <div v-else-if="form.section_mode === 'design'" class="schemeHeader">
        <h4 class="sectionHeading">{{ cur.schemeSuggestions }}</h4>
        <button type="button" class="btnAux" @click="generateSchemes" :disabled="schemeLoading">{{ cur.regenerate }}</button>
      </div>

      <div v-if="form.section_mode === 'design' && form.calc_method !== 'axial_ratio' && schemeLoading" class="schemeLoading">{{ cur.generating }}</div>

      <div v-else-if="form.section_mode === 'design' && form.calc_method !== 'axial_ratio'" class="schemeGrid schemeGrid--three">
        <div class="schemeCard">
          <div class="schemeTop">
            <div class="schemeTitle">{{ cur.cheapScheme }}</div>
            <div class="schemeTag">{{ cur.lowerCost }}</div>
          </div>
          <div v-if="schemes.cheapIsOptimal" class="schemeOptimalNote">{{ cur.cheapIsOptimalHint }}</div>
          <div v-if="schemes.cheap" class="schemeBody">
            <div class="schemeKpis">
              <div class="schemeKpi">
                <div class="schemeKpiLabel">{{ cur.cost }}</div>
                <div class="schemeKpiValue">{{ fmt(schemes.cheap.result.cost_total_yuan, 2) }} {{ curLang === 'zh' ? '元' : 'CNY' }}</div>
                <div class="schemeKpiHint">{{ pct(schemes.cheap.result.cost_total_yuan, result.cost_total_yuan) }}</div>
              </div>
              <div class="schemeKpi">
                <div class="schemeKpiLabel" v-math="schemeMetricLabel"></div>
                <div class="schemeKpiValue">{{ fmt(metricValue(schemes.cheap.result), schemeMetricDigits) }} <span v-math="schemeMetricUnit"></span></div>
                <div class="schemeKpiHint">{{ pct(metricValue(schemes.cheap.result), metricValue(result)) }}</div>
              </div>
            </div>
            <div class="schemeDiff">
              <div v-for="(line, idx) in schemes.cheap.diff" :key="idx" class="schemeDiffLine">{{ line }}</div>
            </div>
            <div class="schemeActions">
              <button class="schemeBtn" @click="applyScheme(schemes.cheap.payload)">{{ cur.applyParams }}</button>
              <button class="schemeBtn primary" @click="calcScheme(schemes.cheap.payload)">{{ cur.calcThis }}</button>
            </div>
          </div>
          <div v-else class="schemeEmpty">{{ cur.noCheapScheme }}</div>
        </div>

        <div class="schemeCard safe">
          <div class="schemeTop">
            <div class="schemeTitle">{{ cur.safeScheme }}</div>
            <div class="schemeTag safe">{{ safeTagText }}</div>
          </div>
          <div v-if="schemes.safe" class="schemeBody">
            <div class="schemeKpis">
              <div class="schemeKpi">
                <div class="schemeKpiLabel" v-math="schemeMetricLabel"></div>
                <div class="schemeKpiValue">{{ fmt(metricValue(schemes.safe.result), schemeMetricDigits) }} <span v-math="schemeMetricUnit"></span></div>
                <div class="schemeKpiHint">{{ pct(metricValue(schemes.safe.result), metricValue(result)) }}</div>
              </div>
              <div class="schemeKpi">
                <div class="schemeKpiLabel">{{ cur.cost }}</div>
                <div class="schemeKpiValue">{{ fmt(schemes.safe.result.cost_total_yuan, 2) }} {{ curLang === 'zh' ? '元' : 'CNY' }}</div>
                <div class="schemeKpiHint">{{ pct(schemes.safe.result.cost_total_yuan, result.cost_total_yuan) }}</div>
              </div>
            </div>
            <div class="schemeDiff">
              <div v-for="(line, idx) in schemes.safe.diff" :key="idx" class="schemeDiffLine">{{ line }}</div>
            </div>
            <div class="schemeActions">
              <button class="schemeBtn" @click="applyScheme(schemes.safe.payload)">{{ cur.applyParams }}</button>
              <button class="schemeBtn primary" @click="calcScheme(schemes.safe.payload)">{{ cur.calcThis }}</button>
            </div>
          </div>
          <div v-else class="schemeEmpty">{{ cur.noSafeScheme }}</div>
        </div>

        <div class="schemeCard green">
          <div class="schemeTop">
            <div class="schemeTitle">{{ cur.greenScheme }}</div>
            <div class="schemeTag green">{{ cur.lowerCarbon }}</div>
          </div>
          <div v-if="schemes.green" class="schemeBody">
            <div class="schemeKpis">
              <div class="schemeKpi">
                <div class="schemeKpiLabel">{{ cur.carbonTotal }}</div>
                <div class="schemeKpiValue">{{ fmt(schemes.green.result.carbon_emission_total_kg, 2) }} <span v-math="'kg \ CO_2e'"></span></div>
                <div class="schemeKpiHint">{{ pct(schemes.green.result.carbon_emission_total_kg, result.carbon_emission_total_kg) }}</div>
              </div>
              <div class="schemeKpi">
                <div class="schemeKpiLabel">{{ cur.cost }}</div>
                <div class="schemeKpiValue">{{ fmt(schemes.green.result.cost_total_yuan, 2) }} {{ curLang === 'zh' ? '元' : 'CNY' }}</div>
                <div class="schemeKpiHint">{{ pct(schemes.green.result.cost_total_yuan, result.cost_total_yuan) }}</div>
              </div>
            </div>
            <div class="schemeKpis" style="margin-top: 8px">
              <div class="schemeKpi">
                <div class="schemeKpiLabel" v-math="schemeMetricLabel"></div>
                <div class="schemeKpiValue">{{ fmt(metricValue(schemes.green.result), schemeMetricDigits) }} <span v-math="schemeMetricUnit"></span></div>
              </div>
            </div>
            <div class="schemeDiff">
              <div v-for="(line, idx) in schemes.green.diff" :key="'g-' + idx" class="schemeDiffLine">{{ line }}</div>
            </div>
            <div class="schemeActions">
              <button class="schemeBtn" @click="applyScheme(schemes.green.payload)">{{ cur.applyParams }}</button>
              <button class="schemeBtn primary" @click="calcScheme(schemes.green.payload)">{{ cur.calcThis }}</button>
            </div>
          </div>
          <div v-else class="schemeEmpty">{{ cur.noGreenScheme }}</div>
        </div>
      </div>

      <div
        v-else-if="form.section_mode === 'verify' && form.calc_method !== 'axial_ratio'"
        class="verifyNoSchemes mutedText"
      >
        {{ cur.verifyNoSchemes }}
      </div>
    </section>

      <div
        v-if="toast.text"
        class="toast"
        role="status"
        aria-live="polite"
        @click="toast.text = ''"
      >
      {{ toast.text }}
    </div>

    <div class="bottomBar">
      <button type="button" class="bottomBtn primary" @click="submit" :disabled="loading || hasErrors" :aria-busy="loading">
        <span v-if="loading" class="btnSpinner light" aria-hidden="true" />
        {{ loading ? cur.calculating : cur.calculate }}
      </button>
      <button class="bottomBtn" @click="jumpToResult">{{ curLang === 'zh' ? '结果' : 'Result' }}</button>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, reactive, ref, watch } from "vue";

const loading = ref(false);
const error = ref("");
const result = ref(null);
const resultSection = ref(null);
const toast = reactive({ text: "", timer: null });
const geoDetails = ref(null);
const steelDetails = ref(null);
const costDetails = ref(null);
const coeffDetails = ref(null);
const methodDetails = ref(null);
const panelState = reactive({ method: true, geo: true, steel: true, cost: true, coeff: false });
const schemeLoading = ref(false);
const schemes = reactive({ cheap: null, safe: null, green: null, cheapIsOptimal: false });
const advancedFeaturesEnabled = ref(false);

function renderMath(tex, element) {
  if (!window.katex || !element) return;
  try {
    window.katex.render(tex, element, {
      throwOnError: false,
      displayMode: false,
    });
  } catch (e) {
    console.error("KaTeX error:", e);
  }
}

const vMath = {
  mounted: (el, binding) => {
    renderMath(binding.value, el);
  },
  updated: (el, binding) => {
    renderMath(binding.value, el);
  },
};

const provinces = [
  "北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", "上海", "江苏",
  "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西",
  "海南", "重庆", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏",
  "新疆", "香港", "澳门", "台湾",
];

/** 地理气候分区（用于「按气候区」直选） */
const climateZoneZhKeys = [
  "季风气候区",
  "海洋性气候区",
  "大陆性气候区",
  "高原山地气候区",
  "干旱半干旱气候区",
  "寒温带气候区",
  "通用气候区",
];

const climateZoneEnLabel = {
  季风气候区: "Monsoon Climate Zone",
  海洋性气候区: "Marine Climate Zone",
  大陆性气候区: "Continental Climate Zone",
  高原山地气候区: "Plateau/Mountain Climate Zone",
  干旱半干旱气候区: "Arid/Semi-Arid Climate Zone",
  寒温带气候区: "Cold-Temperate Climate Zone",
  通用气候区: "General Climate Zone",
};

function climateZoneLabel(zh) {
  if (curLang.value === "zh") return zh;
  return climateZoneEnLabel[zh] || zh;
}

/** GB 50010 常用混凝土轴心抗压强度标准值 f_ck (MPa) */
const concGrades = [
  { key: "C20", fck: 13.4 },
  { key: "C25", fck: 16.7 },
  { key: "C30", fck: 20.1 },
  { key: "C35", fck: 23.4 },
  { key: "C40", fck: 26.8 },
  { key: "C45", fck: 29.6 },
  { key: "C50", fck: 32.4 },
];

const rebarGrades = [
  { key: "HRB335", fy: 335, labelZh: "HRB335", labelEn: "HRB335" },
  { key: "HRB400", fy: 400, labelZh: "HRB400", labelEn: "HRB400" },
  { key: "HRB500", fy: 500, labelZh: "HRB500", labelEn: "HRB500" },
];

function concGradeKeyFromFck(fck) {
  const x = Number(fck);
  if (!Number.isFinite(x)) return "C30";
  let best = concGrades[0];
  let d = Math.abs(x - best.fck);
  for (const g of concGrades) {
    const d2 = Math.abs(x - g.fck);
    if (d2 < d) {
      d = d2;
      best = g;
    }
  }
  return best.key;
}

function rebarKeyFromFy(fy) {
  const x = Number(fy);
  if (!Number.isFinite(x)) return "HRB400";
  let best = rebarGrades[0];
  let d = Math.abs(x - best.fy);
  for (const r of rebarGrades) {
    const d2 = Math.abs(x - r.fy);
    if (d2 < d) {
      d = d2;
      best = r;
    }
  }
  return best.key;
}

const t = {
  zh: {
    title: "广西民族大学建筑工程学院 · 增大截面加固法承载力计算软件",
    expandAll: "展开全部",
    collapseAll: "收起全部",
    example: "示例",
    clear: "清空",
    moreFeatures: "更多功能",
    moreFeaturesActive: "更多功能 · 已开启",
    moreFeaturesOn: "已启用：地区气候、省份与方案建议",
    moreFeaturesOff: "已关闭扩展功能",
    calcMethod: "计算方法",
    methodType: "承载力类型",
    province: "所在省份",
    locationClimate: "地区与气候",
    byProvince: "按省份",
    byClimateZone: "按气候区",
    climateZone: "气候区类型",
    climateZoneHint: "直接选择地理气候分区（如季风气候区，与省份二选一）",
    climateXorHint: "「省份」与「气候区」二选一：按省份则自动推断；按气候区则忽略省份映射。",
    climateHint: "根据省份自动匹配气候类型并给出建议",
    internalForce: "内力",
    wallThickness: "墙厚",
    wallLength: "墙肢长度",
    geoAndMaterial: "几何（mm）与材料强度",
    originalWidth: "原截面宽",
    originalHeight: "原截面高",
    newWidth: "加固后宽",
    newHeight: "加固后高",
    concGradeOld: "原混凝土强度等级",
    concGradeNew: "新混凝土强度等级",
    concFckHint: "对应",
    gb50010Hint: "GB 50010 标准值",
    originalConc: "原混凝土",
    newConc: "加固混凝土",
    steelAndStructure: "钢筋与构造",
    rebarGradeOld: "原纵筋强度等级",
    rebarGradeNew: "新增纵筋强度等级",
    demandMBendingHint: "设计弯矩 M：用于 u=M/M_Rd 校核；填写后方案均在 u≤1 前提下筛选",
    sectionModeLabel: "工作模式",
    sectionDesign: "截面设计",
    sectionVerify: "截面校核",
    designModeHint: "侧重截面与配筋拟定，可生成省钱/安全/低碳方案对比。",
    verifyModeHint: "须按承载力类型填写对应内力，给出 u≤1（或轴压比 n）等校核结论；不生成方案对比。",
    effectsTitle: "作用效应（设计值）",
    demandMVerifyHint: "设计弯矩 M（须填写，用于 u=M/M_Rd）",
    verifyPass: "截面校核：满足",
    verifyFail: "截面校核：不满足",
    verifyNoUtil: "未得到利用率 u",
    verifyNoUtilHint: "请检查内力是否已填、承载力是否返回正常。",
    verifyAxialTitle: "轴压比 n（请与规范限值比对）",
    verifyAxialDetail: "计算得 n = {n}。",
    verifyAxialUnknown: "轴压比未能计算（请检查是否输入轴力 N）。",
    verifyNoSchemes: "校核模式下不生成方案对比；可切换到「截面设计」查看省钱/安全/低碳建议。",
    originalSteelCount: "原纵筋数量",
    originalSteelDia: "原纵筋直径",
    newSteelCount: "新增纵筋数量",
    newSteelDia: "新增纵筋直径",
    originalCover: "原结构保护层",
    newCover: "加固层保护层",
    stirrupDia: "箍筋直径",
    stirrupSpacing: "箍筋间距",
    stirrupLegs: "箍筋肢数",
    costAndUnit: "计量与单价",
    memberLength: "构件长度",
    concPrice: "混凝土单价 (元/m³)",
    steelPrice: "钢筋单价 (元/kg)",
    coefficients: "系数（可选）",
    carbonFactors: "碳排放因子",
    coeffHints: {
      fy: "钢筋屈服强度标准值",
      gamma_s: "钢筋材料分项系数",
      gamma_c: "混凝土材料分项系数",
      alpha1: "等效矩形应力图系数",
      beta1: "受压区等效高度系数",
      ef_conc_prod: "混凝土生产阶段",
      ef_steel_prod: "钢筋生产阶段",
      ef_conc_eol: "混凝土回收处置",
      ef_steel_eol: "钢筋回收处置",
    },
    coeffUnits: {
      fy: "单位：MPa",
      ef_conc_prod: "单位：kg CO₂e / m³",
      ef_steel_prod: "单位：kg CO₂e / kg",
      ef_conc_eol: "单位：kg CO₂e / m³",
      ef_steel_eol: "单位：kg CO₂e / kg",
    },
    midHints: {
      x: "中和轴深度",
      a: "等效受压区高度",
      y_c: "合力作用点至受压边缘距离",
      scale: "钢筋屈服力折算系数",
      as_old: "原纵筋面积",
      as_new: "新增纵筋面积",
      as_total: "纵筋总面积",
      d_old: "原截面有效高度",
      d_new: "加固后有效高度",
      fcd_old: "原混凝土抗压强度设计值",
      fcd_new: "新混凝土抗压强度设计值",
      fyd: "钢筋抗拉强度设计值",
    },
    calculate: "计算",
    calculating: "计算中...",
    results: "计算结果",
    newConcVol: "新增混凝土",
    newSteelWeight: "新增钢筋",
    totalCost: "总成本",
    climateType: "气候类型",
    carbonProd: "生产阶段碳排放",
    carbonEol: "用完后碳排放",
    carbonTotal: "总生命周期碳排放",
    suggestions: "方案详细建议",
    suggestionsTitle: "方案详细建议 (基于 {climate} 气候)",
    suggestionItems: {
      base: "建议定期检查加固界面的粘结状态。",
      severe_cold_1: "严寒地区：建议选用抗冻等级较高的混凝土（如 F200 及以上）。",
      severe_cold_2: "严寒地区：施工时应采取防冻措施，确保新增混凝土的早期强度。",
      cold_1: "寒冷地区：建议考虑冬季施工时的保温养护，防止冻害。",
      hot_summer_cold_winter_1: "夏热冬冷地区：需注意混凝土浇筑后的湿润养护，防止干燥收缩裂缝。",
      hot_summer_warm_winter_1: "夏热冬暖地区：环境湿度大，建议对钢筋进行防锈处理或采用高性能防渗混凝土。",
      mild_1: "温和地区：气候适宜，按常规标准施工即可，重点关注界面处理。",
      util_high: "预警：当前设计利用率已接近 1.0，建议增加截面尺寸或提高钢筋等级以提升安全储备。",
      util_low: "优化建议：当前利用率较低，可尝试减小新增截面尺寸以降低成本与碳排放。",
    },
    climateNames: {
      "严寒": "严寒",
      "寒冷": "寒冷",
      "夏热冬冷": "夏热冬冷",
      "夏热冬暖": "夏热冬暖",
      "温和": "温和",
      "严寒/寒冷": "严寒/寒冷",
      "严寒/温和": "严寒/温和",
      "夏热冬冷/夏热冬暖": "夏热冬冷/夏热冬暖",
      "夏热冬冷/温和": "夏热冬冷/温和",
      "温和/夏热冬暖": "温和/夏热冬暖",
      "通用气候": "通用气候",
      "Severe Cold": "严寒",
      "Cold": "寒冷",
      "Hot Summer and Cold Winter": "夏热冬冷",
      "Hot Summer and Warm Winter": "夏热冬暖",
      "Mild": "温和",
      "Severe Cold / Cold": "严寒/寒冷",
      "Severe Cold / Mild": "严寒/温和",
      "Hot Summer and Cold Winter / Hot Summer and Warm Winter": "夏热冬冷/夏热冬暖",
      "Hot Summer and Cold Winter / Mild": "夏热冬冷/温和",
      "Mild / Hot Summer and Warm Winter": "温和/夏热冬暖",
      "General Climate": "通用气候",
    },
    check: "校核",
    midValues: "中间量（核对用）",
    calcSteps: "计算过程",
    stepLabels: {
      formula: "公式",
      subst: "代入",
      result: "结果",
      note: "说明",
      stepsCount: "步",
    },
    warnings: "告警",
    schemeSuggestions: "方案建议",
    regenerate: "重新生成",
    generating: "正在生成方案…",
    cheapScheme: "更省钱方案",
    safeScheme: "更安全方案",
    lowerCost: "降低成本",
    applyParams: "应用参数",
    calcThis: "计算该方案",
    noCheapScheme: "暂无可生成的省钱方案",
    noSafeScheme: "暂无可生成的安全方案",
    greenScheme: "低碳方案",
    lowerCarbon: "更低碳排",
    noGreenScheme: "未找到满足安全且造价≤基准112%的更低碳方案",
    cheapIsOptimalHint: "当前方案已在安全候选中造价最低（或持平）",
    diffLabels: {
      b1: "b1",
      h1: "h1",
      newRebar: "新增纵筋",
      stirrupSpacing: "箍筋间距 s",
      stirrupLegs: "箍筋肢数",
      wallThickness: "墙厚 t",
      wallLength: "墙肢长度 l_w",
      fckOld: "f_ck,原",
      fckNew: "f_ck,新",
      fyOld: "f_y,原",
      fyNew: "f_y,新",
      defaultVal: "默认",
      noChange: "参数与当前一致",
    },
    toastAutoFill: "已根据计算方法自动填充默认参数（可自行修改）",
    toastFixInput: "请先修正输入项（红框提示）",
    langSwitch: "English",
    cost: "成本",
    axialRatioHint: "轴压比计算不提供方案建议。",
    methodHints: {
      bending_normal: "受弯构件正截面承载力（示例模型）",
      bending_shear: "受弯构件斜截面承载力（简化）",
      axial_compression: "轴心受压承载力（简化）",
      eccentric_compression: "偏心受压承载力（简化校核）",
      column_shear: "对称增大截面柱受剪承载力（简化）",
      axial_ratio: "轴压比 n（请输入 N）",
      shear_wall: "剪力墙增厚加固受剪承载力（简化）",
    },
    options: {
      bending_normal: "受弯正截面承载力",
      bending_shear: "受弯斜截面承载力",
      axial_compression: "轴心受压承载力",
      eccentric_compression: "偏心受压承载力",
      column_shear: "柱受剪承载力",
      axial_ratio: "轴压比",
      shear_wall: "剪力墙增厚受剪承载力",
    },
    provinces: {
      "北京": "北京", "天津": "天津", "河北": "河北", "山西": "山西", "内蒙古": "内蒙古",
      "辽宁": "辽宁", "吉林": "吉林", "黑龙江": "黑龙江", "上海": "上海", "江苏": "江苏",
      "浙江": "浙江", "安徽": "安徽", "福建": "福建", "江西": "江西", "山东": "山东",
      "河南": "河南", "湖北": "湖北", "湖南": "湖南", "广东": "广东", "广西": "广西",
      "海南": "海南", "重庆": "重庆", "四川": "四川", "贵州": "贵州", "云南": "云南",
      "西藏": "西藏", "陕西": "陕西", "甘肃": "甘肃", "青海": "青海", "宁夏": "宁夏",
      "新疆": "新疆", "香港": "香港", "澳门": "澳门", "台湾": "台湾"
    },
    errors: {
      gt0: "请输入大于 0 的数值",
      ge0: "请输入不小于 0 的数值",
      ge0_int: "请输入不小于 0 的整数",
      int: "请输入整数",
      b1_lt_b0: "b1 不能小于 b0",
      h1_lt_h0: "h1 不能小于 h0",
      dia_req: "数量大于 0 时直径必须大于 0",
      demandRequired: "校核模式须填写有效数值（>0）",
      demandNonNeg: "校核模式须填写有效数值（≥0）",
    },
    safeTags: {
      lower_u: "降低校核系数",
      lower_n: "降低轴压比",
      lower: "降低指标",
      higher: "提高承载力",
    }
  },
  en: {
    title: "GXMZU College of Civil Engineering · RC Jacket Reinforcement Software",
    expandAll: "Expand All",
    collapseAll: "Collapse All",
    example: "Example",
    clear: "Clear",
    moreFeatures: "More features",
    moreFeaturesActive: "More features · On",
    moreFeaturesOn: "Enabled: region/climate, province, and scheme suggestions",
    moreFeaturesOff: "Extended features hidden",
    calcMethod: "Calculation Method",
    methodType: "Reinforcement Type",
    province: "Province",
    locationClimate: "Location & climate",
    byProvince: "By province",
    byClimateZone: "By climate zone",
    climateZone: "Climate zone",
    climateZoneHint: "Pick a geographic climate zone directly (e.g., monsoon; mutually exclusive with province).",
    climateXorHint: "Choose either province (climate inferred) or climate zone (province mapping ignored).",
    climateHint: "Automatically match climate type and give suggestions based on province",
    internalForce: "Internal Force",
    wallThickness: "Wall Thickness",
    wallLength: "Wall Length",
    geoAndMaterial: "Geometry (mm) & Material Strength",
    originalWidth: "Orig. Width",
    originalHeight: "Orig. Height",
    newWidth: "Reinf. Width",
    newHeight: "Reinf. Height",
    concGradeOld: "Original concrete grade",
    concGradeNew: "New concrete grade",
    concFckHint: "Corresponding",
    gb50010Hint: "GB 50010 characteristic value",
    originalConc: "Orig. Concrete",
    newConc: "New Concrete",
    steelAndStructure: "Rebar & Construction",
    rebarGradeOld: "Original longitudinal bar grade",
    rebarGradeNew: "Added longitudinal bar grade",
    demandMBendingHint: "Design moment M: used for u = M / M_Rd; with M set, schemes require u ≤ 1",
    sectionModeLabel: "Work mode",
    sectionDesign: "Section design",
    sectionVerify: "Section verification",
    designModeHint: "Focus on sizing and rebar; enables cheaper/safer/lower-carbon scheme suggestions.",
    verifyModeHint: "Requires design forces for the selected check; shows u≤1 (or axial ratio n) conclusions; no scheme comparison.",
    effectsTitle: "Design actions",
    demandMVerifyHint: "Design moment M (required for u = M / M_Rd)",
    verifyPass: "Section check: OK",
    verifyFail: "Section check: Not OK",
    verifyNoUtil: "Utilization u not available",
    verifyNoUtilHint: "Check that forces are entered and capacity is returned.",
    verifyAxialTitle: "Axial ratio n (compare to code limits)",
    verifyAxialDetail: "Computed n = {n}.",
    verifyAxialUnknown: "Axial ratio could not be computed (check axial force N).",
    verifyNoSchemes: "Verification mode does not generate scheme comparisons; switch to Section design for suggestions.",
    originalSteelCount: "Orig. Rebar Count",
    originalSteelDia: "Orig. Rebar Dia.",
    newSteelCount: "New Rebar Count",
    newSteelDia: "New Rebar Dia.",
    originalCover: "Orig. Cover",
    newCover: "New Cover",
    stirrupDia: "Stirrup Dia.",
    stirrupSpacing: "Stirrup Spacing",
    stirrupLegs: "Stirrup Legs",
    costAndUnit: "Measurement & Unit Price",
    memberLength: "Length",
    concPrice: "Conc. Price (CNY/m³)",
    steelPrice: "Steel Price (CNY/kg)",
    coefficients: "Coeffs (Optional)",
    carbonFactors: "Carbon emission factors",
    coeffHints: {
      fy: "Rebar yield strength (standard value)",
      gamma_s: "Partial factor for steel",
      gamma_c: "Partial factor for concrete",
      alpha1: "Equivalent rectangular stress block factor",
      beta1: "Compression zone height factor",
      ef_conc_prod: "Concrete production stage",
      ef_steel_prod: "Steel production stage",
      ef_conc_eol: "Concrete end-of-life",
      ef_steel_eol: "Steel end-of-life",
    },
    coeffUnits: {
      fy: "Unit: MPa",
      ef_conc_prod: "Unit: kg CO₂e / m³",
      ef_steel_prod: "Unit: kg CO₂e / kg",
      ef_conc_eol: "Unit: kg CO₂e / m³",
      ef_steel_eol: "Unit: kg CO₂e / kg",
    },
    midHints: {
      x: "Neutral axis depth",
      a: "Equivalent compression zone height",
      y_c: "Resultant force distance from compression edge",
      scale: "Steel yield force scaling factor",
      as_old: "Original rebar area",
      as_new: "Added rebar area",
      as_total: "Total rebar area",
      d_old: "Original effective depth",
      d_new: "Effective depth after jacketing",
      fcd_old: "Original concrete design compressive strength",
      fcd_new: "New concrete design compressive strength",
      fyd: "Rebar design tensile strength",
    },
    calculate: "Calculate",
    calculating: "Calculating...",
    results: "Results",
    newConcVol: "New Conc.",
    newSteelWeight: "New Steel",
    totalCost: "Total Cost",
    climateType: "Climate",
    carbonProd: "Production Carbon",
    carbonEol: "End-of-Life Carbon",
    carbonTotal: "Total Life-Cycle Carbon",
    suggestions: "Scheme Suggestions",
    suggestionsTitle: "Scheme Suggestions (based on {climate})",
    suggestionItems: {
      base: "It is recommended to periodically check the bonding status of the reinforcement interface.",
      severe_cold_1: "Severe Cold Zone: It is recommended to use concrete with high frost resistance (e.g., F200 or above).",
      severe_cold_2: "Severe Cold Zone: Take anti-freezing measures during construction to ensure early strength of new concrete.",
      cold_1: "Cold Zone: Consider thermal insulation curing during winter construction to prevent frost damage.",
      hot_summer_cold_winter_1: "Hot Summer and Cold Winter Zone: Pay attention to moist curing after concrete pouring to prevent drying shrinkage cracks.",
      hot_summer_warm_winter_1: "Hot Summer and Warm Winter Zone: High environmental humidity, consider rust prevention for rebars or use high-performance impermeable concrete.",
      mild_1: "Mild Zone: Favorable climate, follow standard construction procedures with focus on interface treatment.",
      util_high: "Warning: The current utilization is close to 1.0. Consider increasing section dimensions or rebar grade to improve safety margins.",
      util_low: "Optimization suggestion: The current utilization is low. Try reducing the additional section size to lower costs and carbon emissions.",
    },
    climateNames: {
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
      "Severe Cold": "Severe Cold",
      "Cold": "Cold",
      "Hot Summer and Cold Winter": "Hot Summer and Cold Winter",
      "Hot Summer and Warm Winter": "Hot Summer and Warm Winter",
      "Mild": "Mild",
      "Severe Cold / Cold": "Severe Cold / Cold",
      "Severe Cold / Mild": "Severe Cold / Mild",
      "Hot Summer and Cold Winter / Hot Summer and Warm Winter": "Hot Summer and Cold Winter / Hot Summer and Warm Winter",
      "Hot Summer and Cold Winter / Mild": "Hot Summer and Cold Winter / Mild",
      "Mild / Hot Summer and Warm Winter": "Mild / Hot Summer and Warm Winter",
      "General Climate": "General Climate",
    },
    check: "Check",
    midValues: "Intermediate Values",
    calcSteps: "Calculation Steps",
    stepLabels: {
      formula: "Formula",
      subst: "Subst.",
      result: "Result",
      note: "Note",
      stepsCount: "steps",
    },
    warnings: "Warnings",
    schemeSuggestions: "Schemes",
    regenerate: "Regenerate",
    generating: "Generating...",
    cheapScheme: "Cheaper Scheme",
    safeScheme: "Safer Scheme",
    lowerCost: "Lower Cost",
    applyParams: "Apply",
    calcThis: "Calculate",
    noCheapScheme: "No cheaper scheme available",
    noSafeScheme: "No safer scheme available",
    greenScheme: "Lower-carbon scheme",
    lowerCarbon: "Lower CO₂e",
    noGreenScheme: "No lower-carbon scheme found that is safe and within ~112% of baseline cost",
    cheapIsOptimalHint: "Current design already has the lowest (or tied) cost among safe options",
    diffLabels: {
      b1: "b1",
      h1: "h1",
      newRebar: "Added rebar",
      stirrupSpacing: "Stirrup spacing s",
      stirrupLegs: "Stirrup legs",
      wallThickness: "Wall thickness t",
      wallLength: "Wall length l_w",
      fckOld: "f_ck, orig.",
      fckNew: "f_ck, new",
      fyOld: "f_y, orig.",
      fyNew: "f_y, new",
      defaultVal: "default",
      noChange: "Same as current parameters",
    },
    toastAutoFill: "Parameters auto-filled based on method",
    toastFixInput: "Please fix input errors (red boxes)",
    langSwitch: "中文",
    cost: "Cost",
    axialRatioHint: "Axial ratio calculation does not provide scheme suggestions.",
    methodHints: {
      bending_normal: "Normal section capacity for flexural members",
      bending_shear: "Shear capacity for flexural members (simplified)",
      axial_compression: "Axial compression capacity (simplified)",
      eccentric_compression: "Eccentric compression capacity (simplified)",
      column_shear: "Shear capacity for columns (simplified)",
      axial_ratio: "Axial ratio n (please input N)",
      shear_wall: "Shear capacity for shear walls (simplified)",
    },
    options: {
      bending_normal: "Flexural Capacity",
      bending_shear: "Shear Capacity",
      axial_compression: "Axial Compression",
      eccentric_compression: "Eccentric Compression",
      column_shear: "Column Shear",
      axial_ratio: "Axial Ratio",
      shear_wall: "Shear Wall Shear",
    },
    provinces: {
      "北京": "Beijing", "天津": "Tianjin", "河北": "Hebei", "山西": "Shanxi", "内蒙古": "Inner Mongolia",
      "辽宁": "Liaoning", "吉林": "Jilin", "黑龙江": "Heilongjiang", "上海": "Shanghai", "江苏": "Jiangsu",
      "浙江": "Zhejiang", "安徽": "Anhui", "福建": "Fujian", "江西": "Jiangxi", "山东": "Shandong",
      "河南": "Henan", "湖北": "Hubei", "湖南": "Hunan", "广东": "Guangdong", "广西": "Guangxi",
      "海南": "Hainan", "重庆": "Chongqing", "四川": "Sichuan", "贵州": "Guizhou", "云南": "Yunnan",
      "西藏": "Tibet", "陕西": "Shaanxi", "甘肃": "Gansu", "青海": "Qinghai", "宁夏": "Ningxia",
      "新疆": "Xinjiang", "香港": "Hong Kong", "澳门": "Macau", "台湾": "Taiwan"
    },
    errors: {
      gt0: "Enter value > 0",
      ge0: "Enter value >= 0",
      ge0_int: "Enter integer >= 0",
      int: "Enter an integer",
      b1_lt_b0: "b1 cannot be less than b0",
      h1_lt_h0: "h1 cannot be less than h0",
      dia_req: "Diameter required if count > 0",
      demandRequired: "Verification mode requires a valid value (>0)",
      demandNonNeg: "Verification mode requires a valid value (≥0)",
    },
    safeTags: {
      lower_u: "Lower Util.",
      lower_n: "Lower Ratio",
      lower: "Lower Index",
      higher: "Improve Capacity",
    }
  }
};

const curLang = ref("zh");
const cur = computed(() => t[curLang.value]);

const calcStepTitleEn = {
  "材料设计强度": "Material Design Strength",
  "纵筋面积": "Rebar Area",
  "有效高度（自顶边向下）": "Effective Height (from top)",
  "受拉钢筋合力（按屈服）": "Tension Force (at yield)",
  "钢筋降阶（受压区不足以平衡）": "Rebar Scaling (insufficient compression zone)",
  "平衡求中和轴与受压合力": "Balance Equation for Neutral Axis",
  "受弯承载力": "Bending Capacity",
  "材料用量与成本": "Material Quantities and Cost",
  "受剪承载力（简化）": "Shear Capacity (simplified)",
  "受剪校核": "Shear Check",
  "轴心受压承载力（简化）": "Axial Compression Capacity (simplified)",
  "轴压校核": "Axial Compression Check",
  "轴压比": "Axial Ratio",
  "剪力墙受剪承载力（简化）": "Shear Wall Shear Capacity (simplified)",
  "轴压承载力（简化）": "Axial Capacity (simplified)",
  "受弯承载力（用于偏心受压校核）": "Bending Capacity (for eccentric check)",
  "偏心受压校核（简化）": "Eccentric Compression Check (simplified)",
};

const calcStepTitleZh = Object.fromEntries(
  Object.entries(calcStepTitleEn).map(([zh, en]) => [en, zh]),
);

const calcStepUnitEn = { 元: "CNY" };
const calcStepUnitZh = { CNY: "元" };

function localizedCalcStepTitle(title) {
  if (!title) return title;
  if (curLang.value === "en") return calcStepTitleEn[title] || title;
  return calcStepTitleZh[title] || title;
}

function localizedCalcStepUnit(unit) {
  if (!unit) return unit;
  if (curLang.value === "en") return calcStepUnitEn[unit] || unit;
  return calcStepUnitZh[unit] || unit;
}

function localizedCalcStepNote(note) {
  return note;
}

function isMathNote(note) {
  if (!note || typeof note !== "string") return false;
  return /\\frac|\\max|\\cdot|\\text|[\^_]\{/.test(note);
}

function toggleAdvancedFeatures() {
  advancedFeaturesEnabled.value = !advancedFeaturesEnabled.value;
  showToast(advancedFeaturesEnabled.value ? cur.value.moreFeaturesOn : cur.value.moreFeaturesOff);
}

function toggleLang() {
  curLang.value = curLang.value === "zh" ? "en" : "zh";
  showToast(curLang.value === "zh" ? "已切换至中文" : "Switched to English");
}

const form = reactive({
  section_mode: "design",
  calc_method: "bending_normal",
  province: "北京",
  climate_source: "province",
  climate_type_direct: "季风气候区",
  lang: curLang,
  b0_mm: 300,
  h0_mm: 500,
  b1_mm: 400,
  h1_mm: 600,
  conc_grade_old: "C25",
  conc_grade_new: "C30",
  fck_old_mpa: 16.7,
  fck_new_mpa: 20.1,
  rebar_grade_old: "HRB400",
  rebar_grade_new: "HRB400",
  cover_old_mm: 30,
  cover_new_mm: 30,
  stirrup_dia_mm: 8,
  stirrup_spacing_mm: 150,
  stirrup_legs: 2,
  rebar_old: { count: 4, dia_mm: 16 },
  rebar_new: { count: 4, dia_mm: 16 },
  member_length_m: 1.0,
  price_conc_yuan_per_m3: 450,
  price_steel_yuan_per_kg: 4.8,
  demand_n_kn: null,
  demand_m_knm: null,
  demand_v_kn: null,
  wall_thickness_mm: null,
  wall_length_mm: null,
  coeff: {
    fy_mpa: 400,
    fy_old_mpa: 400,
    fy_new_mpa: 400,
    gamma_s: 1.15,
    gamma_c: 1.4,
    alpha1: 1.0,
    beta1: 0.8,
    ef_conc_prod: 280.0,
    ef_steel_prod: 2.3,
    ef_conc_eol: 15.0,
    ef_steel_eol: 0.15,
  },
});

const methodHint = computed(() => {
  return cur.value.methodHints[form.calc_method] || "";
});

const climateLocationLabel = computed(() => {
  if (form.climate_source === "climate" && form.climate_type_direct) {
    return climateZoneLabel(form.climate_type_direct);
  }
  return cur.value.provinces[form.province] || form.province;
});

watch(
  () => form.climate_source,
  (src) => {
    if (src === "climate" && !form.climate_type_direct) {
      form.climate_type_direct = "季风气候区";
    }
  },
);

watch(
  () => form.section_mode,
  () => {
    schemes.cheap = null;
    schemes.safe = null;
    schemes.green = null;
    schemes.cheapIsOptimal = false;
  },
);

const showShearParams = computed(() => form.calc_method === "bending_shear" || form.calc_method === "column_shear");
const showDemandN = computed(() => ["axial_compression", "eccentric_compression", "axial_ratio"].includes(form.calc_method));
const showDemandM = computed(() => ["eccentric_compression", "bending_normal"].includes(form.calc_method));
const showDemandV = computed(() => ["bending_shear", "column_shear", "shear_wall"].includes(form.calc_method));
const showAnyDemand = computed(() => showDemandN.value || showDemandM.value || showDemandV.value);

function fckFromConcKey(key) {
  const g = concGrades.find((x) => x.key === key);
  return g ? g.fck : null;
}

function syncGradesFromCoeff() {
  form.conc_grade_old = concGradeKeyFromFck(form.fck_old_mpa);
  form.conc_grade_new = concGradeKeyFromFck(form.fck_new_mpa);
  form.rebar_grade_old = rebarKeyFromFy(form.coeff.fy_old_mpa);
  form.rebar_grade_new = rebarKeyFromFy(form.coeff.fy_new_mpa);
  const fo = Number(form.coeff.fy_old_mpa);
  const fn = Number(form.coeff.fy_new_mpa);
  if (Number.isFinite(fo) && Number.isFinite(fn)) {
    form.coeff.fy_mpa = Math.max(fo, fn);
  }
}

watch(
  () => form.conc_grade_old,
  (k) => {
    const f = fckFromConcKey(k);
    if (f != null) form.fck_old_mpa = f;
  },
);
watch(
  () => form.conc_grade_new,
  (k) => {
    const f = fckFromConcKey(k);
    if (f != null) form.fck_new_mpa = f;
  },
);
watch(
  () => form.rebar_grade_old,
  (k) => {
    const r = rebarGrades.find((x) => x.key === k);
    if (r) {
      form.coeff.fy_old_mpa = r.fy;
      form.coeff.fy_mpa = Math.max(Number(form.coeff.fy_old_mpa), Number(form.coeff.fy_new_mpa));
    }
  },
);
watch(
  () => form.rebar_grade_new,
  (k) => {
    const r = rebarGrades.find((x) => x.key === k);
    if (r) {
      form.coeff.fy_new_mpa = r.fy;
      form.coeff.fy_mpa = Math.max(Number(form.coeff.fy_old_mpa), Number(form.coeff.fy_new_mpa));
    }
  },
);

watch(
  () => form.calc_method,
  (m, prev) => {
    if (!m || m === prev) return;
    if (form.section_mode !== "design") return;

    let changed = false;
    const toNum = (v) => Number(v);
    const isFiniteNum = (v) => Number.isFinite(toNum(v));
    const setIf = (cond, setter) => {
      if (!cond) return;
      setter();
      changed = true;
    };

    if (m === "bending_shear" || m === "column_shear") {
      setIf(!(toNum(form.stirrup_spacing_mm) > 0), () => (form.stirrup_spacing_mm = 150));
      setIf(!(isFiniteNum(form.stirrup_legs) && toNum(form.stirrup_legs) >= 0), () => (form.stirrup_legs = 2));
      setIf(form.demand_v_kn == null || form.demand_v_kn === "" || !isFiniteNum(form.demand_v_kn), () => (form.demand_v_kn = 200));
    }

    if (m === "axial_compression" || m === "axial_ratio") {
      setIf(form.demand_n_kn == null || form.demand_n_kn === "" || !isFiniteNum(form.demand_n_kn), () => (form.demand_n_kn = 1000));
    }

    if (m === "eccentric_compression") {
      setIf(form.demand_n_kn == null || form.demand_n_kn === "" || !isFiniteNum(form.demand_n_kn), () => (form.demand_n_kn = 1000));
      setIf(form.demand_m_knm == null || form.demand_m_knm === "" || !isFiniteNum(form.demand_m_knm), () => (form.demand_m_knm = 200));
    }

    if (m === "bending_normal") {
      setIf(form.demand_m_knm == null || form.demand_m_knm === "" || !isFiniteNum(form.demand_m_knm), () => (form.demand_m_knm = 150));
    }

    if (m === "shear_wall") {
      setIf(form.wall_thickness_mm == null || form.wall_thickness_mm === "" || !isFiniteNum(form.wall_thickness_mm), () => (form.wall_thickness_mm = toNum(form.b1_mm)));
      setIf(form.wall_length_mm == null || form.wall_length_mm === "" || !isFiniteNum(form.wall_length_mm), () => (form.wall_length_mm = toNum(form.h1_mm)));
      setIf(form.demand_v_kn == null || form.demand_v_kn === "" || !isFiniteNum(form.demand_v_kn), () => (form.demand_v_kn = 200));
    }

    if (changed) {
      showToast("已根据计算方法自动填充默认参数（可自行修改）");
    }
  },
);

const errors = computed(() => {
  const e = {};
  const tErr = cur.value.errors;

  if (!(Number(form.b0_mm) > 0)) e.b0_mm = tErr.gt0;
  if (!(Number(form.h0_mm) > 0)) e.h0_mm = tErr.gt0;
  if (!(Number(form.b1_mm) > 0)) e.b1_mm = tErr.gt0;
  if (!(Number(form.h1_mm) > 0)) e.h1_mm = tErr.gt0;
  if (Number(form.b1_mm) > 0 && Number(form.b0_mm) > 0 && Number(form.b1_mm) < Number(form.b0_mm)) e.b1_mm = tErr.b1_lt_b0;
  if (Number(form.h1_mm) > 0 && Number(form.h0_mm) > 0 && Number(form.h1_mm) < Number(form.h0_mm)) e.h1_mm = tErr.h1_lt_h0;

  if (!(Number(form.fck_old_mpa) > 0)) e.fck_old_mpa = tErr.gt0;
  if (!(Number(form.fck_new_mpa) > 0)) e.fck_new_mpa = tErr.gt0;

  if (!(Number(form.rebar_old.count) >= 0)) e.rebar_old_count = tErr.ge0_int;
  if (Number.isFinite(Number(form.rebar_old.count)) && Number(form.rebar_old.count) % 1 !== 0) e.rebar_old_count = tErr.int;
  if (Number(form.rebar_old.count) > 0 && !(Number(form.rebar_old.dia_mm) > 0)) e.rebar_old_dia_mm = tErr.dia_req;

  if (!(Number(form.rebar_new.count) >= 0)) e.rebar_new_count = tErr.ge0_int;
  if (Number.isFinite(Number(form.rebar_new.count)) && Number(form.rebar_new.count) % 1 !== 0) e.rebar_new_count = tErr.int;
  if (Number(form.rebar_new.count) > 0 && !(Number(form.rebar_new.dia_mm) > 0)) e.rebar_new_dia_mm = tErr.dia_req;

  if (!(Number(form.cover_old_mm) >= 0)) e.cover_old_mm = tErr.ge0;
  if (!(Number(form.cover_new_mm) >= 0)) e.cover_new_mm = tErr.ge0;
  if (!(Number(form.stirrup_dia_mm) >= 0)) e.stirrup_dia_mm = tErr.ge0;

  if (!(Number(form.member_length_m) > 0)) e.member_length_m = tErr.gt0;
  if (!(Number(form.price_conc_yuan_per_m3) >= 0)) e.price_conc_yuan_per_m3 = tErr.ge0;
  if (!(Number(form.price_steel_yuan_per_kg) >= 0)) e.price_steel_yuan_per_kg = tErr.ge0;

  if (showShearParams.value && !(Number(form.stirrup_spacing_mm) > 0)) e.stirrup_spacing_mm = tErr.gt0;
  if (showShearParams.value && !(Number(form.stirrup_legs) >= 0)) e.stirrup_legs = tErr.ge0_int;
  if (showShearParams.value && Number.isFinite(Number(form.stirrup_legs)) && Number(form.stirrup_legs) % 1 !== 0) e.stirrup_legs = tErr.int;

  if (!(Number(form.coeff.fy_mpa) > 0)) e.fy_mpa = tErr.gt0;
  if (!(Number(form.coeff.gamma_s) > 0)) e.gamma_s = tErr.gt0;
  if (!(Number(form.coeff.gamma_c) > 0)) e.gamma_c = tErr.gt0;
  if (!(Number(form.coeff.alpha1) > 0)) e.alpha1 = tErr.gt0;
  if (!(Number(form.coeff.beta1) > 0)) e.beta1 = tErr.gt0;

  if (form.section_mode === "verify") {
    if (showDemandN.value) {
      const v = form.demand_n_kn;
      if (v == null || v === "" || !Number.isFinite(Number(v)) || Number(v) <= 0) {
        e.demand_n_kn = tErr.demandRequired;
      }
    }
    if (showDemandM.value) {
      const v = form.demand_m_knm;
      if (form.calc_method === "eccentric_compression") {
        if (v == null || v === "" || !Number.isFinite(Number(v)) || Number(v) < 0) {
          e.demand_m_knm = tErr.demandNonNeg;
        }
      } else if (v == null || v === "" || !Number.isFinite(Number(v)) || Number(v) <= 0) {
        e.demand_m_knm = tErr.demandRequired;
      }
    }
    if (showDemandV.value) {
      const v = form.demand_v_kn;
      if (v == null || v === "" || !Number.isFinite(Number(v)) || Number(v) <= 0) {
        e.demand_v_kn = tErr.demandRequired;
      }
    }
  }

  return e;
});

const hasErrors = computed(() => Object.keys(errors.value).length > 0);

function metricInfo(method, res) {
  const r = res || {};
  const u = Number(r.utilization);
  if (Number.isFinite(u)) return { label: "u", unit: "-", digits: 3, better: "lower" };

  if (method === "axial_ratio") return { label: "n", unit: "-", digits: 4, better: "lower" };

  if (method === "bending_normal") return { label: "M_{Rd}", unit: "kN \cdot m", digits: 2, better: "higher" };
  if (method === "axial_compression") return { label: "N_{Rd}", unit: "kN", digits: 2, better: "higher" };
  if (method === "eccentric_compression") return { label: "N_{Rd}", unit: "kN", digits: 2, better: "higher" };
  if (method === "bending_shear") return { label: "V_{Rd}", unit: "kN", digits: 2, better: "higher" };
  if (method === "column_shear") return { label: "V_{Rd}", unit: "kN", digits: 2, better: "higher" };
  if (method === "shear_wall") return { label: "V_{Rd}", unit: "kN", digits: 2, better: "higher" };
  return { label: "R", unit: "", digits: 2, better: "higher" };
}

function metricValue(res) {
  const r = res || {};
  const u = Number(r.utilization);
  if (Number.isFinite(u)) return u;

  if (form.calc_method === "axial_ratio") return Number(r.axial_ratio);
  if (form.calc_method === "bending_normal") return Number(r.m_capacity_knm);
  if (form.calc_method === "axial_compression") return Number(r.n_capacity_kn);
  if (form.calc_method === "eccentric_compression") return Number(r.n_capacity_kn);
  if (form.calc_method === "bending_shear") return Number(r.v_capacity_kn);
  if (form.calc_method === "column_shear") return Number(r.v_capacity_kn);
  if (form.calc_method === "shear_wall") return Number(r.v_capacity_kn);
  return NaN;
}

const schemeMetric = computed(() => metricInfo(form.calc_method, result.value));
const schemeMetricLabel = computed(() => schemeMetric.value.label);
const schemeMetricUnit = computed(() => schemeMetric.value.unit);
const schemeMetricDigits = computed(() => schemeMetric.value.digits);
const safeTagText = computed(() => {
  const tSafe = cur.value.safeTags;
  if (String(schemeMetric.value.label).includes("u")) return tSafe.lower_u;
  if (schemeMetric.value.label === "n") return tSafe.lower_n;
  return schemeMetric.value.better === "lower" ? tSafe.lower : tSafe.higher;
});

const verifyShowsUtilHero = computed(() => {
  if (form.section_mode !== "verify" || !result.value) return false;
  return Number.isFinite(Number(result.value.utilization));
});

const primaryLabel = computed(() => {
  if (verifyShowsUtilHero.value) return "u";
  const m = form.calc_method;
  if (m === "bending_normal") return "M_{Rd}";
  if (m === "bending_shear") return "V_{Rd}";
  if (m === "axial_compression") return "N_{Rd}";
  if (m === "eccentric_compression") return "N_{Rd}";
  if (m === "column_shear") return "V_{Rd}";
  if (m === "axial_ratio") return "n";
  if (m === "shear_wall") return "V_{Rd}";
  return "R";
});

const primaryUnit = computed(() => {
  if (verifyShowsUtilHero.value) return "-";
  const m = form.calc_method;
  if (m === "bending_normal") return "kN \cdot m";
  if (m === "bending_shear") return "kN";
  if (m === "axial_compression") return "kN";
  if (m === "eccentric_compression") return "kN";
  if (m === "column_shear") return "kN";
  if (m === "axial_ratio") return "-";
  if (m === "shear_wall") return "kN";
  return "";
});

const primaryValue = computed(() => {
  if (!result.value) return null;
  if (verifyShowsUtilHero.value) return result.value.utilization;
  const m = form.calc_method;
  if (m === "bending_normal") return result.value.m_capacity_knm;
  if (m === "bending_shear") return result.value.v_capacity_kn;
  if (m === "axial_compression") return result.value.n_capacity_kn;
  if (m === "eccentric_compression") return result.value.n_capacity_kn;
  if (m === "column_shear") return result.value.v_capacity_kn;
  if (m === "axial_ratio") return result.value.axial_ratio;
  if (m === "shear_wall") return result.value.v_capacity_kn;
  return null;
});

const primaryDigits = computed(() => {
  if (verifyShowsUtilHero.value) return 3;
  if (form.calc_method === "axial_ratio") return 4;
  return 2;
});

const verifyVerdict = computed(() => {
  if (form.section_mode !== "verify" || !result.value) return null;
  const res = result.value;
  const m = form.calc_method;
  if (m === "axial_ratio") {
    const n = Number(res.axial_ratio);
    if (!Number.isFinite(n)) {
      return { kind: "unknown", title: cur.value.verifyAxialUnknown, detail: null };
    }
    return {
      kind: "info",
      title: cur.value.verifyAxialTitle,
      detail: cur.value.verifyAxialDetail.replace("{n}", fmt(n, 4)),
    };
  }
  const u = Number(res.utilization);
  if (!Number.isFinite(u)) {
    return { kind: "unknown", title: cur.value.verifyNoUtil, detail: cur.value.verifyNoUtilHint };
  }
  if (u <= 1) {
    return {
      kind: "pass",
      title: cur.value.verifyPass,
      detail: (curLang.value === "zh" ? "当前" : "Current") + ` u = ${fmt(u, 3)}`,
    };
  }
  return {
    kind: "fail",
    title: cur.value.verifyFail,
    detail: (curLang.value === "zh" ? "当前" : "Current") + ` u = ${fmt(u, 3)}`,
  };
});

const displayClimateType = computed(() => {
  if (!result.value?.climate_type) return "";
  const name = cur.value.climateNames[result.value.climate_type];
  return name || result.value.climate_type;
});

const displaySuggestions = computed(() => {
  if (!advancedFeaturesEnabled.value || !result.value) return [];
  const fromApi = result.value.suggestions;
  if (Array.isArray(fromApi) && fromApi.length) return fromApi;
  return [];
});

watch(curLang, async () => {
  if (!result.value) return;
  try {
    result.value = await evaluatePayload(payloadFromForm());
    if (form.section_mode === "design" && form.calc_method !== "axial_ratio") {
      await generateSchemes();
    }
  } catch {
    /* keep previous result if refresh fails */
  }
});

async function submit() {
  if (hasErrors.value) {
    showToast(cur.value.toastFixInput);
    openAllPanels();
    return;
  }

  loading.value = true;
  error.value = "";
  result.value = null;
  schemes.cheap = null;
  schemes.safe = null;
  schemes.green = null;
  schemes.cheapIsOptimal = false;

  try {
    const basePayload = payloadFromForm();
    result.value = await evaluatePayload(basePayload);
    await nextTick();
    scrollResultIntoView();
    if (form.section_mode === "design") {
      generateSchemes();
    }
  } catch (e) {
    error.value = e?.message || "请求失败";
    showToast(error.value);
  } finally {
    loading.value = false;
  }
}

function scrollBehavior() {
  if (typeof window === "undefined") return "smooth";
  return window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
}

function scrollResultIntoView() {
  if (!resultSection.value) return;
  resultSection.value.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
}

function payloadFromForm() {
  return {
    calc_method: String(form.calc_method),
    province: String(form.province),
    climate_source: form.climate_source === "climate" ? "climate" : "province",
    climate_type_direct: form.climate_source === "climate" ? String(form.climate_type_direct || "") : null,
    b0_mm: Number(form.b0_mm),
    h0_mm: Number(form.h0_mm),
    b1_mm: Number(form.b1_mm),
    h1_mm: Number(form.h1_mm),
    fck_old_mpa: Number(form.fck_old_mpa),
    fck_new_mpa: Number(form.fck_new_mpa),
    cover_old_mm: Number(form.cover_old_mm),
    cover_new_mm: Number(form.cover_new_mm),
    stirrup_dia_mm: Number(form.stirrup_dia_mm),
    stirrup_spacing_mm: Number(form.stirrup_spacing_mm),
    stirrup_legs: Number(form.stirrup_legs),
    rebar_old: { count: Number(form.rebar_old.count), dia_mm: Number(form.rebar_old.dia_mm) },
    rebar_new: { count: Number(form.rebar_new.count), dia_mm: Number(form.rebar_new.dia_mm) },
    member_length_m: Number(form.member_length_m),
    price_conc_yuan_per_m3: Number(form.price_conc_yuan_per_m3),
    price_steel_yuan_per_kg: Number(form.price_steel_yuan_per_kg),
    demand_n_kn: form.demand_n_kn == null || form.demand_n_kn === "" ? null : Number(form.demand_n_kn),
    demand_m_knm: form.demand_m_knm == null || form.demand_m_knm === "" ? null : Number(form.demand_m_knm),
    demand_v_kn: form.demand_v_kn == null || form.demand_v_kn === "" ? null : Number(form.demand_v_kn),
    wall_thickness_mm: form.wall_thickness_mm == null || form.wall_thickness_mm === "" ? null : Number(form.wall_thickness_mm),
    wall_length_mm: form.wall_length_mm == null || form.wall_length_mm === "" ? null : Number(form.wall_length_mm),
    coeff: {
      fy_mpa: Number(form.coeff.fy_mpa),
      fy_old_mpa: Number(form.coeff.fy_old_mpa),
      fy_new_mpa: Number(form.coeff.fy_new_mpa),
      gamma_s: Number(form.coeff.gamma_s),
      gamma_c: Number(form.coeff.gamma_c),
      alpha1: Number(form.coeff.alpha1),
      beta1: Number(form.coeff.beta1),
      ef_conc_prod: form.coeff.ef_conc_prod != null ? Number(form.coeff.ef_conc_prod) : null,
      ef_steel_prod: form.coeff.ef_steel_prod != null ? Number(form.coeff.ef_steel_prod) : null,
      ef_conc_eol: form.coeff.ef_conc_eol != null ? Number(form.coeff.ef_conc_eol) : null,
      ef_steel_eol: form.coeff.ef_steel_eol != null ? Number(form.coeff.ef_steel_eol) : null,
    },
    lang: String(curLang.value),
  };
}

async function evaluatePayload(payload) {
  const resp = await fetch("/api/calc", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(text || `HTTP ${resp.status}`);
  }

  return await resp.json();
}

function fmt(v, digits) {
  const n = Number(v);
  if (!Number.isFinite(n)) return "-";
  return n.toFixed(Number(digits ?? 2));
}

function pct(v, base) {
  const a = Number(v);
  const b = Number(base);
  if (!(Number.isFinite(a) && Number.isFinite(b) && b !== 0)) return "";
  const d = ((a - b) / b) * 100;
  const sign = d > 0 ? "+" : "";
  return `${sign}${d.toFixed(1)}%`;
}

function clamp(n, lo, hi) {
  return Math.max(lo, Math.min(hi, n));
}

function diffLines(basePayload, newPayload) {
  const labels = cur.value.diffLabels;
  const sep = curLang.value === "zh" ? "：" : ": ";
  const arrow = " → ";
  const lines = [];
  const add = (label, a, b, unit = "") => {
    const na = Number(a);
    const nb = Number(b);
    const bothNum = Number.isFinite(na) && Number.isFinite(nb);
    if (bothNum) {
      if (na === nb) return;
    } else {
      if (String(a) === String(b)) return;
    }
    lines.push(`${label}${sep}${a}${unit}${arrow}${b}${unit}`);
  };

  add(labels.b1, basePayload.b1_mm, newPayload.b1_mm, "mm");
  add(labels.h1, basePayload.h1_mm, newPayload.h1_mm, "mm");
  add(labels.newRebar, `${basePayload.rebar_new.count}Ø${basePayload.rebar_new.dia_mm}`, `${newPayload.rebar_new.count}Ø${newPayload.rebar_new.dia_mm}`);
  if (basePayload.stirrup_spacing_mm != null && newPayload.stirrup_spacing_mm != null) {
    add(labels.stirrupSpacing, basePayload.stirrup_spacing_mm, newPayload.stirrup_spacing_mm, "mm");
  }
  if (basePayload.stirrup_legs != null && newPayload.stirrup_legs != null) {
    add(labels.stirrupLegs, basePayload.stirrup_legs, newPayload.stirrup_legs);
  }
  if (basePayload.wall_thickness_mm != null || newPayload.wall_thickness_mm != null) {
    add(labels.wallThickness, basePayload.wall_thickness_mm ?? labels.defaultVal, newPayload.wall_thickness_mm ?? labels.defaultVal, "mm");
  }
  if (basePayload.wall_length_mm != null || newPayload.wall_length_mm != null) {
    add(labels.wallLength, basePayload.wall_length_mm ?? labels.defaultVal, newPayload.wall_length_mm ?? labels.defaultVal, "mm");
  }
  add(labels.fckOld, basePayload.fck_old_mpa, newPayload.fck_old_mpa, " MPa");
  add(labels.fckNew, basePayload.fck_new_mpa, newPayload.fck_new_mpa, " MPa");
  if (basePayload.coeff && newPayload.coeff) {
    add(labels.fyOld, basePayload.coeff.fy_old_mpa, newPayload.coeff.fy_old_mpa, " MPa");
    add(labels.fyNew, basePayload.coeff.fy_new_mpa, newPayload.coeff.fy_new_mpa, " MPa");
  }
  return lines.length ? lines : [labels.noChange];
}

async function generateSchemes() {
  if (!result.value) return;
  if (schemeLoading.value) return;
  if (form.section_mode !== "design") {
    schemes.cheap = null;
    schemes.safe = null;
    schemes.green = null;
    schemes.cheapIsOptimal = false;
    return;
  }
  if (form.calc_method === "axial_ratio") {
    schemes.cheap = null;
    schemes.safe = null;
    schemes.green = null;
    schemes.cheapIsOptimal = false;
    return;
  }

  schemeLoading.value = true;
  schemes.cheap = null;
  schemes.safe = null;
  schemes.green = null;
  schemes.cheapIsOptimal = false;

  try {
    const basePayload = payloadFromForm();
    const baseCost = Number(result.value.cost_total_yuan);
    const baseMetricInfo = metricInfo(basePayload.calc_method, result.value);
    const baseMetricVal = metricValue(result.value);

    const diaList = [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32];
    const idx = diaList.indexOf(Number(basePayload.rebar_new.dia_mm));
    const diaDown = idx > 0 ? diaList[idx - 1] : null;
    const diaUp = idx >= 0 && idx < diaList.length - 1 ? diaList[idx + 1] : null;

    const cheapCandidates = [];
    const safeCandidates = [];

    const shrinkSteps = [20, 40];
    for (const step of shrinkSteps) {
      const p1 = structuredClone(basePayload);
      p1.b1_mm = clamp(basePayload.b1_mm - step, basePayload.b0_mm, basePayload.b1_mm);
      p1.h1_mm = clamp(basePayload.h1_mm - step, basePayload.h0_mm, basePayload.h1_mm);
      if (p1.b1_mm !== basePayload.b1_mm || p1.h1_mm !== basePayload.h1_mm) cheapCandidates.push(p1);
    }
    for (const step of [20, 40]) {
      const p1 = structuredClone(basePayload);
      p1.b1_mm = basePayload.b1_mm + step;
      p1.h1_mm = basePayload.h1_mm + step;
      safeCandidates.push(p1);
    }

    if (basePayload.rebar_new.count > 0) {
      for (let c = basePayload.rebar_new.count - 1; c >= 0 && c >= basePayload.rebar_new.count - 6; c -= 1) {
        const p = structuredClone(basePayload);
        p.rebar_new.count = c;
        cheapCandidates.push(p);
      }
    }
    if (diaDown && basePayload.rebar_new.count > 0) {
      const p = structuredClone(basePayload);
      p.rebar_new.dia_mm = diaDown;
      cheapCandidates.push(p);
    }
    for (const addBars of [2, 4]) {
      const p = structuredClone(basePayload);
      p.rebar_new.count = basePayload.rebar_new.count + addBars;
      safeCandidates.push(p);
    }
    if (diaUp && basePayload.rebar_new.count > 0) {
      const p = structuredClone(basePayload);
      p.rebar_new.dia_mm = diaUp;
      safeCandidates.push(p);
    }

    if (basePayload.calc_method === "bending_shear" || basePayload.calc_method === "column_shear") {
      for (const s of [200, 250, 300]) {
        const p = structuredClone(basePayload);
        p.stirrup_spacing_mm = s;
        cheapCandidates.push(p);
      }
      for (const s of [120, 100, 80]) {
        const p = structuredClone(basePayload);
        p.stirrup_spacing_mm = s;
        safeCandidates.push(p);
      }
      for (const legs of [Math.max(0, basePayload.stirrup_legs - 1), basePayload.stirrup_legs + 2]) {
        const p = structuredClone(basePayload);
        p.stirrup_legs = legs;
        if (legs <= basePayload.stirrup_legs) cheapCandidates.push(p);
        else safeCandidates.push(p);
      }
    }

    const greenCandidates = [];
    const newConcIdx = concGrades.findIndex((g) => Math.abs(Number(g.fck) - Number(basePayload.fck_new_mpa)) < 0.05);
    if (newConcIdx > 0) {
      for (let i = newConcIdx - 1; i >= 0 && i >= newConcIdx - 2; i -= 1) {
        const p = structuredClone(basePayload);
        p.fck_new_mpa = concGrades[i].fck;
        greenCandidates.push(p);
      }
    }
    const rebarNewIdx = rebarGrades.findIndex((r) => Math.abs(Number(r.fy) - Number(basePayload.coeff.fy_new_mpa)) < 1);
    if (rebarNewIdx > 0) {
      const lower = rebarGrades[rebarNewIdx - 1];
      const p = structuredClone(basePayload);
      p.coeff = { ...p.coeff, fy_new_mpa: lower.fy, fy_mpa: Math.max(Number(p.coeff.fy_old_mpa), lower.fy) };
      greenCandidates.push(p);
    }
    if (rebarNewIdx >= 0 && rebarNewIdx < rebarGrades.length - 1) {
      const higher = rebarGrades[rebarNewIdx + 1];
      const p = structuredClone(basePayload);
      p.coeff = { ...p.coeff, fy_new_mpa: higher.fy, fy_mpa: Math.max(Number(p.coeff.fy_old_mpa), higher.fy) };
      greenCandidates.push(p);
    }

    const evalMany = async (payloads) => {
      const out = [];
      const seen = new Set();
      for (const p of payloads) {
        const key = JSON.stringify(p);
        if (seen.has(key)) continue;
        seen.add(key);
        try {
          const r = await evaluatePayload(p);
          out.push({ payload: p, result: r });
        } catch {
          continue;
        }
      }
      return out;
    };

    const cheapEval = await evalMany(cheapCandidates);
    const safeEval = await evalMany(safeCandidates);
    const greenEval = await evalMany(greenCandidates);

    const passesUtil = (r) => {
      const u = Number(r?.utilization);
      if (!Number.isFinite(u)) return true;
      return u <= 1.0001;
    };

    const payloadKey = (p) => JSON.stringify(p);

    const mergeEval = (lists) => {
      const seen = new Set();
      const out = [];
      for (const list of lists) {
        for (const x of list) {
          const k = payloadKey(x.payload);
          if (seen.has(k)) continue;
          seen.add(k);
          out.push(x);
        }
      }
      return out;
    };

    const baseEntry = { payload: basePayload, result: result.value };
    const allForCheap = mergeEval([[baseEntry], cheapEval, greenEval]);

    const pickCheap = () => {
      const utilMode = Number.isFinite(Number(result.value?.utilization));
      let pool = allForCheap.filter((x) => Number.isFinite(metricValue(x.result)) && passesUtil(x.result));
      if (utilMode) {
        if (!pool.length) return { choice: null, optimal: false };
        pool.sort((a, b) => Number(a.result.cost_total_yuan) - Number(b.result.cost_total_yuan));
        const winner = pool[0];
        const optimal = payloadKey(winner.payload) === payloadKey(basePayload);
        return { choice: winner, optimal };
      }
      const tol = 0.05;
      const baseOk = Number.isFinite(baseMetricVal);
      let feasible = pool.filter((x) => {
        const mv = metricValue(x.result);
        if (!Number.isFinite(mv)) return false;
        if (!baseOk) return true;
        if (baseMetricInfo.better === "higher") return mv >= baseMetricVal * (1 - tol);
        return mv <= baseMetricVal * (1 + tol);
      });
      if (!feasible.length) feasible = allForCheap.filter((x) => Number.isFinite(metricValue(x.result)) && passesUtil(x.result));
      if (!feasible.length) return { choice: null, optimal: false };
      feasible.sort((a, b) => Number(a.result.cost_total_yuan) - Number(b.result.cost_total_yuan));
      const winner = feasible[0];
      const optimal = payloadKey(winner.payload) === payloadKey(basePayload);
      return { choice: winner, optimal };
    };

    const pickSafe = () => {
      const candidates = safeEval.filter((x) => Number.isFinite(metricValue(x.result)) && passesUtil(x.result));
      if (!candidates.length) return null;
      const bounded = candidates.filter((x) => Number(x.result.cost_total_yuan) <= baseCost * 1.3);
      const pool = bounded.length ? bounded : candidates;
      if (baseMetricInfo.better === "higher") return pool.sort((a, b) => metricValue(b.result) - metricValue(a.result))[0];
      return pool.sort((a, b) => metricValue(a.result) - metricValue(b.result))[0];
    };

    const pickGreen = () => {
      const baseCarbon = Number(result.value.carbon_emission_total_kg);
      const union = mergeEval([cheapEval, safeEval, greenEval, [baseEntry]]);
      const safeOnes = union.filter((x) => passesUtil(x.result));
      if (!safeOnes.length) return null;
      const cap112 = safeOnes.filter((x) => Number(x.result.cost_total_yuan) <= baseCost * 1.12);
      const pool = cap112.length ? cap112 : safeOnes.filter((x) => Number(x.result.cost_total_yuan) <= baseCost * 1.2);
      if (!pool.length) return null;
      const better = pool.filter((x) => Number(x.result.carbon_emission_total_kg) < baseCarbon - 1e-6);
      if (!better.length) return null;
      return better.sort((a, b) => Number(a.result.carbon_emission_total_kg) - Number(b.result.carbon_emission_total_kg))[0];
    };

    const { choice: cheap, optimal: cheapOpt } = pickCheap();
    const safe = pickSafe();
    const green = pickGreen();

    schemes.cheapIsOptimal = !!cheapOpt;
    schemes.cheap = cheap
      ? { payload: cheap.payload, result: cheap.result, diff: diffLines(basePayload, cheap.payload) }
      : null;
    schemes.safe = safe
      ? { payload: safe.payload, result: safe.result, diff: diffLines(basePayload, safe.payload) }
      : null;
    schemes.green = green
      ? { payload: green.payload, result: green.result, diff: diffLines(basePayload, green.payload) }
      : null;
  } finally {
    schemeLoading.value = false;
  }
}

function applyScheme(payload) {
  form.calc_method = payload.calc_method || "bending_normal";
  form.province = payload.province || form.province;
  form.climate_source = payload.climate_source ?? "province";
  form.climate_type_direct = payload.climate_type_direct ?? form.climate_type_direct ?? "季风气候区";
  form.b0_mm = payload.b0_mm;
  form.h0_mm = payload.h0_mm;
  form.b1_mm = payload.b1_mm;
  form.h1_mm = payload.h1_mm;
  form.fck_old_mpa = payload.fck_old_mpa;
  form.fck_new_mpa = payload.fck_new_mpa;
  form.cover_old_mm = payload.cover_old_mm;
  form.cover_new_mm = payload.cover_new_mm;
  form.stirrup_dia_mm = payload.stirrup_dia_mm;
  form.stirrup_spacing_mm = payload.stirrup_spacing_mm ?? form.stirrup_spacing_mm;
  form.stirrup_legs = payload.stirrup_legs ?? form.stirrup_legs;
  form.rebar_old.count = payload.rebar_old.count;
  form.rebar_old.dia_mm = payload.rebar_old.dia_mm;
  form.rebar_new.count = payload.rebar_new.count;
  form.rebar_new.dia_mm = payload.rebar_new.dia_mm;
  form.member_length_m = payload.member_length_m;
  form.price_conc_yuan_per_m3 = payload.price_conc_yuan_per_m3;
  form.price_steel_yuan_per_kg = payload.price_steel_yuan_per_kg;
  form.demand_n_kn = payload.demand_n_kn ?? null;
  form.demand_m_knm = payload.demand_m_knm ?? null;
  form.demand_v_kn = payload.demand_v_kn ?? null;
  form.wall_thickness_mm = payload.wall_thickness_mm ?? null;
  form.wall_length_mm = payload.wall_length_mm ?? null;
  form.coeff.fy_mpa = payload.coeff.fy_mpa;
  form.coeff.fy_old_mpa = payload.coeff.fy_old_mpa ?? payload.coeff.fy_mpa;
  form.coeff.fy_new_mpa = payload.coeff.fy_new_mpa ?? payload.coeff.fy_mpa;
  form.coeff.gamma_s = payload.coeff.gamma_s;
  form.coeff.gamma_c = payload.coeff.gamma_c;
  form.coeff.alpha1 = payload.coeff.alpha1;
  form.coeff.beta1 = payload.coeff.beta1;
  form.coeff.ef_conc_prod = payload.coeff.ef_conc_prod ?? form.coeff.ef_conc_prod;
  form.coeff.ef_steel_prod = payload.coeff.ef_steel_prod ?? form.coeff.ef_steel_prod;
  form.coeff.ef_conc_eol = payload.coeff.ef_conc_eol ?? form.coeff.ef_conc_eol;
  form.coeff.ef_steel_eol = payload.coeff.ef_steel_eol ?? form.coeff.ef_steel_eol;
  syncGradesFromCoeff();
  showToast(curLang.value === "zh" ? "已应用方案参数" : "Scheme parameters applied");
  openAllPanels();
}

async function calcScheme(payload) {
  if (schemeLoading.value) return;
  loading.value = true;
  error.value = "";
  result.value = null;
  schemes.cheap = null;
  schemes.safe = null;
  schemes.green = null;
  schemes.cheapIsOptimal = false;

  try {
    applyScheme(payload);
    const r = await evaluatePayload(payload);
    result.value = r;
    await nextTick();
    scrollResultIntoView();
    generateSchemes();
  } catch (e) {
    error.value = e?.message || "请求失败";
    showToast(error.value);
  } finally {
    loading.value = false;
  }
}

function showToast(text) {
  toast.text = String(text || "");
  if (toast.timer) {
    clearTimeout(toast.timer);
  }
  toast.timer = setTimeout(() => {
    toast.text = "";
    toast.timer = null;
  }, 2500);
}

async function jumpToResult() {
  if (!result.value) {
    showToast(curLang.value === "zh" ? "请先计算后查看结果" : "Please calculate first to see results");
    return;
  }
  await nextTick();
  scrollResultIntoView();
}

function incOldCount(delta) {
  const cur = Number(form.rebar_old.count);
  const next = Math.max(0, (Number.isFinite(cur) ? cur : 0) + Number(delta || 0));
  form.rebar_old.count = Math.trunc(next);
}

function incNewCount(delta) {
  const cur = Number(form.rebar_new.count);
  const next = Math.max(0, (Number.isFinite(cur) ? cur : 0) + Number(delta || 0));
  form.rebar_new.count = Math.trunc(next);
}

function syncPanelState(key, evt) {
  const target = evt?.target;
  if (!target) return;
  panelState[key] = !!target.open;
}

function openAllPanels() {
  if (methodDetails.value) methodDetails.value.open = true;
  if (geoDetails.value) geoDetails.value.open = true;
  if (steelDetails.value) steelDetails.value.open = true;
  if (costDetails.value) costDetails.value.open = true;
  if (coeffDetails.value) coeffDetails.value.open = true;
  panelState.method = true;
  panelState.geo = true;
  panelState.steel = true;
  panelState.cost = true;
  panelState.coeff = true;
}

function closeAllPanels() {
  if (methodDetails.value) methodDetails.value.open = false;
  if (geoDetails.value) geoDetails.value.open = false;
  if (steelDetails.value) steelDetails.value.open = false;
  if (costDetails.value) costDetails.value.open = false;
  if (coeffDetails.value) coeffDetails.value.open = false;
  panelState.method = false;
  panelState.geo = false;
  panelState.steel = false;
  panelState.cost = false;
  panelState.coeff = false;
}

function fillExample() {
  form.section_mode = "design";
  form.calc_method = "bending_normal";
  form.province = "北京";
  form.climate_source = "province";
  form.climate_type_direct = "季风气候区";
  form.b0_mm = 300;
  form.h0_mm = 500;
  form.b1_mm = 400;
  form.h1_mm = 600;
  form.conc_grade_old = "C25";
  form.conc_grade_new = "C30";
  form.fck_old_mpa = fckFromConcKey("C25");
  form.fck_new_mpa = fckFromConcKey("C30");
  form.rebar_grade_old = "HRB400";
  form.rebar_grade_new = "HRB400";
  form.coeff.fy_old_mpa = 400;
  form.coeff.fy_new_mpa = 400;
  form.coeff.fy_mpa = 400;
  form.cover_old_mm = 30;
  form.cover_new_mm = 30;
  form.stirrup_dia_mm = 8;
  form.stirrup_spacing_mm = 150;
  form.stirrup_legs = 2;
  form.rebar_old.count = 4;
  form.rebar_old.dia_mm = 16;
  form.rebar_new.count = 4;
  form.rebar_new.dia_mm = 16;
  form.member_length_m = 1.0;
  form.price_conc_yuan_per_m3 = 450;
  form.price_steel_yuan_per_kg = 4.8;
  form.demand_n_kn = null;
  form.demand_m_knm = null;
  form.demand_v_kn = null;
  form.wall_thickness_mm = null;
  form.wall_length_mm = null;
  form.coeff.fy_mpa = 400;
  form.coeff.gamma_s = 1.15;
  form.coeff.gamma_c = 1.4;
  form.coeff.alpha1 = 1.0;
  form.coeff.beta1 = 0.8;
  form.coeff.ef_conc_prod = 280.0;
  form.coeff.ef_steel_prod = 2.3;
  form.coeff.ef_conc_eol = 15.0;
  form.coeff.ef_steel_eol = 0.15;
  showToast(cur.value.toastAutoFill);
  openAllPanels();
}

function resetForm() {
  form.section_mode = "design";
  form.calc_method = "bending_normal";
  form.province = "北京";
  form.climate_source = "province";
  form.climate_type_direct = "季风气候区";
  form.b0_mm = 0;
  form.h0_mm = 0;
  form.b1_mm = 0;
  form.h1_mm = 0;
  form.conc_grade_old = "C20";
  form.conc_grade_new = "C20";
  form.fck_old_mpa = fckFromConcKey("C20");
  form.fck_new_mpa = fckFromConcKey("C20");
  form.rebar_grade_old = "HRB400";
  form.rebar_grade_new = "HRB400";
  form.coeff.fy_mpa = 400;
  form.coeff.fy_old_mpa = 400;
  form.coeff.fy_new_mpa = 400;
  form.cover_old_mm = 0;
  form.cover_new_mm = 0;
  form.stirrup_dia_mm = 0;
  form.stirrup_spacing_mm = 150;
  form.stirrup_legs = 2;
  form.rebar_old.count = 0;
  form.rebar_old.dia_mm = 0;
  form.rebar_new.count = 0;
  form.rebar_new.dia_mm = 0;
  form.member_length_m = 1.0;
  form.price_conc_yuan_per_m3 = 0;
  form.price_steel_yuan_per_kg = 0;
  form.demand_n_kn = null;
  form.demand_m_knm = null;
  form.demand_v_kn = null;
  form.wall_thickness_mm = null;
  form.wall_length_mm = null;
  form.coeff.ef_conc_prod = 280.0;
  form.coeff.ef_steel_prod = 2.3;
  form.coeff.ef_conc_eol = 15.0;
  form.coeff.ef_steel_eol = 0.15;
  showToast(curLang.value === "zh" ? "已清空输入" : "Input cleared");
  openAllPanels();
}
</script>

<style scoped>
.page {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 20px;
  padding-left: calc(20px + env(safe-area-inset-left));
  padding-right: calc(20px + env(safe-area-inset-right));
  padding-top: 16px;
  padding-bottom: 32px;
  scroll-padding-top: 96px;
  font-family:
    ui-sans-serif,
    system-ui,
    -apple-system,
    "Segoe UI",
    Roboto,
    "PingFang SC",
    "Microsoft YaHei",
    Arial,
    sans-serif;
  color: var(--text);
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
  --bg: #f4f7fc;
  --surface: #ffffff;
  --line: #e4e8f0;
  --line-strong: #d1d9e6;
  --text: #1e293b;
  --text-muted: #64748b;
  --accent: #5568e8;
  --accent-hover: #4456d4;
  --accent-soft: #eef1ff;
  --accent-wash: #e8f1fc;
  --teal: #0d9488;
  --violet: #7c3aed;
  --amber: #ca8a04;
  --slate-num: #475569;
  --focus: 0 0 0 3px rgba(85, 104, 232, 0.28);
  --c-bg: var(--surface);
  --c-border: var(--line);
  --c-text: var(--text);
  --c-muted: var(--text-muted);
  --c-accent: var(--accent);
  --glow: var(--focus);
  background: var(--bg);
}
.page > * {
  position: relative;
}
.page h2 {
  font-size: 1.125rem;
  font-weight: 800;
  letter-spacing: -0.025em;
  line-height: 1.35;
  margin: 0;
  flex: 1;
  min-width: 0;
  color: var(--text);
}
.stickyTop {
  position: sticky;
  top: 0;
  z-index: 20;
  margin: 0 -20px 16px;
  margin-left: calc(-20px - env(safe-area-inset-left));
  margin-right: calc(-20px - env(safe-area-inset-right));
  padding: 14px 20px 12px;
  padding-left: calc(20px + env(safe-area-inset-left));
  padding-right: calc(20px + env(safe-area-inset-right));
  background: color-mix(in srgb, var(--surface) 92%, transparent);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--line);
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin: 0 0 10px;
}
.langBtn {
  flex-shrink: 0;
  align-self: center;
  padding: 7px 13px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.langBtn:hover {
  background: var(--accent-soft);
  border-color: color-mix(in srgb, var(--accent) 35%, var(--line));
  color: var(--accent);
}
.langBtn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.modeBar {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 10px 14px;
}
.modeSegmented {
  flex: 1 1 260px;
}
.modeHint {
  flex: 1 1 220px;
  font-size: 12px;
  line-height: 1.45;
  font-weight: 600;
}
.sectionSubheading {
  margin: 6px 0 2px;
  font-size: 13px;
  font-weight: 800;
  color: var(--text-muted);
}
.verifyBanner {
  margin: 0 0 16px;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--line);
}
.verifyBannerTitle {
  font-size: 15px;
  font-weight: 800;
}
.verifyBannerDetail {
  margin-top: 6px;
  font-size: 13px;
  font-weight: 700;
  line-height: 1.4;
}
.verifyBanner--pass {
  background: color-mix(in srgb, #059669 10%, var(--surface));
  border-color: color-mix(in srgb, #059669 32%, var(--line));
  color: #065f46;
}
.verifyBanner--fail {
  background: color-mix(in srgb, #dc2626 10%, var(--surface));
  border-color: color-mix(in srgb, #dc2626 30%, var(--line));
  color: #991b1b;
}
.verifyBanner--unknown {
  background: #f8fafc;
  color: #475569;
}
.verifyBanner--info {
  background: color-mix(in srgb, var(--accent) 8%, var(--surface));
  border-color: color-mix(in srgb, var(--accent) 28%, var(--line));
  color: #1e3a5f;
}
.verifyNoSchemes {
  margin-top: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  background: rgba(248, 250, 252, 0.95);
  border: 1px dashed var(--line);
  font-size: 13px;
  font-weight: 700;
}
.topActions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin: 0;
}
.toolbarSep {
  width: 1px;
  height: 18px;
  background: var(--line);
  margin: 0 4px;
  flex-shrink: 0;
}
.btnAux {
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #f1f5f9;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  touch-action: manipulation;
  transition:
    background 0.18s ease,
    border-color 0.18s ease,
    color 0.18s ease;
}
.btnAux:hover:not(:disabled) {
  background: #e2e8f0;
  border-color: var(--line-strong);
  color: var(--text);
}
.btnAux:active:not(:disabled) {
  transform: translateY(0.5px);
}
.btnAux:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.btnAux:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.btnAuxToggle--on {
  background: color-mix(in srgb, var(--accent) 12%, #f1f5f9);
  border-color: color-mix(in srgb, var(--accent) 40%, var(--line));
  color: #1e3a5f;
}
.btnAuxToggle--on:hover:not(:disabled) {
  background: color-mix(in srgb, var(--accent) 18%, #e2e8f0);
  border-color: color-mix(in srgb, var(--accent) 50%, var(--line-strong));
  color: #1e3a5f;
}
.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.card {
  border: 1px solid var(--line);
  padding: 0;
  border-radius: 12px;
  background: var(--surface);
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}
.details {
  padding: 0;
  overflow: hidden;
}
.panelContent {
  padding: 4px 16px 16px;
}
.summary {
  list-style: none;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  cursor: pointer;
  user-select: none;
  background: var(--surface);
  border-bottom: 1px solid transparent;
  transition:
    background 0.22s ease,
    border-color 0.22s ease;
}
details[open].panel > .summary {
  border-bottom-color: var(--line);
  background: color-mix(in srgb, var(--accent-wash) 35%, var(--surface));
}
.summary::-webkit-details-marker {
  display: none;
}
.summaryTitle {
  font-weight: 700;
  font-size: 0.9375rem;
  color: var(--text);
}
.summaryRight {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}
.summaryHint {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
}
.summaryChevron {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  flex-shrink: 0;
  transition: transform 0.28s cubic-bezier(0.4, 0, 0.2, 1);
}
.summaryChevron::before {
  content: "";
  display: block;
  width: 7px;
  height: 7px;
  border-right: 2px solid var(--text-muted);
  border-bottom: 2px solid var(--text-muted);
  transform: rotate(-45deg);
  margin-top: -2px;
  transition: transform 0.28s cubic-bezier(0.4, 0, 0.2, 1);
}
details[open] > .summary .summaryChevron {
  transform: rotate(180deg);
}
@supports (interpolate-size: allow-keywords) {
  :root {
    interpolate-size: allow-keywords;
  }
  details.panel::details-content {
    transition:
      height 0.32s cubic-bezier(0.4, 0, 0.2, 1),
      content-visibility 0.32s allow-discrete;
  }
}
.divider {
  height: 1px;
  background: var(--line);
  margin: 14px 0;
}
.row {
  display: grid;
  grid-template-columns: minmax(140px, 200px) 1fr;
  gap: 12px 16px;
  align-items: center;
  margin: 10px 0;
}
.row label {
  text-align: right;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-muted);
  line-height: 1.35;
}
.panelContent--coeff .row {
  grid-template-columns: minmax(168px, 280px) 1fr;
}
.coeffSymbol {
  display: inline-flex;
  align-items: center;
  max-width: 100%;
  overflow-x: auto;
  line-height: 1.2;
}
.coeffLabel {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  align-items: baseline;
  gap: 4px 6px;
}
.labelAnnot {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  line-height: 1.3;
  text-align: right;
}
input {
  width: 100%;
  padding: 9px 11px;
  box-sizing: border-box;
  font-size: 15px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fafbfd;
  color: var(--text);
  transition: border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
}
input:focus {
  outline: none;
  border-color: color-mix(in srgb, var(--accent) 55%, var(--line));
  background: var(--surface);
  box-shadow: var(--focus);
}
.field {
  width: 100%;
}
.segmented {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 16px;
  align-items: center;
}
.segItem {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
}
.segItem input {
  width: auto;
  margin: 0;
}
.help {
  margin-top: 5px;
  font-size: 12px;
  line-height: 1.35;
}
.errorText {
  color: #be123c;
}
.mutedText {
  color: var(--text-muted);
}
input.invalid {
  border-color: #e11d48;
  box-shadow: 0 0 0 3px rgba(225, 29, 72, 0.12);
}
.stepper {
  display: grid;
  grid-template-columns: 40px 1fr 40px;
  gap: 8px;
  align-items: center;
}
.stepBtn {
  height: 38px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #f8fafc;
  font-size: 17px;
  font-weight: 600;
  color: var(--text);
  touch-action: manipulation;
  transition: background 0.15s, border-color 0.15s;
}
.stepBtn:hover {
  background: #f1f5f9;
  border-color: var(--line-strong);
}
.stepBtn:active {
  transform: translateY(0.5px);
}
.select {
  width: 100%;
  padding: 9px 11px;
  box-sizing: border-box;
  font-size: 15px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fafbfd;
  color: var(--text);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.select:focus {
  outline: none;
  border-color: color-mix(in srgb, var(--accent) 55%, var(--line));
  box-shadow: var(--focus);
}
.checkBar {
  margin-top: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 12px 14px;
  background: var(--accent-wash);
}
.checkTitle {
  font-weight: 700;
  font-size: 14px;
}
.checkNote {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
  margin-top: 3px;
}
.checkValue {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  font-weight: 700;
  font-size: 15px;
  color: var(--accent);
}
.resultsTitle {
  margin: 0 0 4px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
}
.sectionHeading {
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--text);
}
.ctaBar {
  margin-top: 20px;
  padding-top: 4px;
}
.kpiGrid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-top: 14px;
}
.kpiCard {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px 14px 12px;
  background: var(--surface);
}
.kpiCard--hero {
  background: linear-gradient(165deg, var(--accent-soft) 0%, var(--surface) 48%);
  border-color: color-mix(in srgb, var(--accent) 28%, var(--line));
}
.kpiCard--hero .kpiLabel {
  color: var(--accent);
  font-weight: 600;
}
.kpiCard--conc .kpiValue {
  color: var(--teal);
}
.kpiCard--steel .kpiValue {
  color: var(--violet);
}
.kpiCard--cost .kpiValue {
  color: var(--amber);
}
.kpiCard--sub {
  background: #f8fafc;
  border-style: solid;
  border-color: var(--line);
}
.kpiLabel {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
}
.kpiValue {
  font-size: 22px;
  font-weight: 800;
  margin-top: 6px;
  line-height: 1.15;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}
.kpiValue--xl {
  font-size: 30px;
  font-weight: 800;
  color: var(--accent);
}
.kpiValue--lg {
  font-size: 24px;
  font-weight: 800;
}
.kpiUnit {
  color: var(--text-muted);
  font-size: 12px;
  margin-top: 4px;
  font-weight: 500;
}
.kpiValueSecondary {
  font-size: 17px;
  font-weight: 700;
}
.accentTeal {
  color: var(--teal);
}
.accentViolet {
  color: var(--violet);
}
.accentSlate {
  color: var(--slate-num);
}
.actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
button:focus-visible:not(:disabled) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.error {
  color: #be123c;
  margin-left: 8px;
  font-size: 14px;
  font-weight: 500;
}
.resultsCard {
  margin-top: 20px;
  padding: 20px 22px 22px;
}
.kpiGridFollow {
  margin-top: 12px;
}
.suggestionsBox {
  margin-top: 14px;
  padding: 14px 16px;
  background: var(--accent-soft);
  border: 1px solid color-mix(in srgb, var(--accent) 22%, var(--line));
  border-radius: 10px;
}
.suggestionsHeading {
  margin: 0 0 8px 0;
  color: var(--accent);
  font-size: 13px;
  font-weight: 700;
}
.suggestionsList {
  margin: 0;
  padding-left: 20px;
}
.suggestionsItem {
  margin-bottom: 4px;
  font-size: 14px;
  line-height: 1.45;
}
.midValuesHeading {
  margin-top: 12px;
  margin-bottom: 0;
}
.coeffSubheading {
  margin: 8px 0;
  font-size: 0.95rem;
}
.stepUnitSuffix {
  margin-left: 4px;
}
.warnTitle {
  font-weight: 600;
}
.btnPrimary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 28px;
  border-radius: 10px;
  border: 1px solid color-mix(in srgb, var(--accent) 88%, #1e1b4b);
  background: var(--accent);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  min-height: 48px;
  letter-spacing: 0.02em;
  box-shadow: 0 2px 8px color-mix(in srgb, var(--accent) 35%, transparent);
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
}
.btnPrimary:hover:not(:disabled) {
  background: var(--accent-hover);
  box-shadow: 0 4px 16px color-mix(in srgb, var(--accent) 42%, transparent);
}
.btnPrimary:disabled {
  opacity: 0.55;
  cursor: not-allowed;
  box-shadow: none;
  transform: none;
}
.btnSpinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #fff;
  border-radius: 50%;
  animation: btnSpin 0.65s linear infinite;
  flex-shrink: 0;
}
.btnSpinner.light {
  border-color: rgba(255, 255, 255, 0.25);
  border-top-color: rgba(255, 255, 255, 0.95);
}
@media (prefers-reduced-motion: reduce) {
  .btnSpinner {
    animation: none;
    border-top-color: rgba(255, 255, 255, 0.55);
    border-color: rgba(255, 255, 255, 0.35);
  }
}
@keyframes btnSpin {
  to {
    transform: rotate(360deg);
  }
}
.kpi {
  margin: 6px 0;
}
.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  margin: 4px 0;
}
.midGrid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 8px;
}
.midItem {
  display: grid;
  grid-template-columns: minmax(92px, 1.15fr) 1fr auto;
  align-items: start;
  gap: 6px;
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 8px 10px;
  background: #f8fafc;
}
.midKeyCol {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.midKey {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  color: var(--text-muted);
  font-size: 13px;
}
.midAnnot {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  line-height: 1.25;
  word-break: break-word;
}
.midVal {
  text-align: right;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}
.midUnit {
  color: var(--text-muted);
  text-align: right;
  white-space: nowrap;
}
.stepsDetails {
  margin-top: 14px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface);
  overflow: hidden;
}
.stepsDetails .panelContent.stepsBody {
  padding: 6px 16px 16px;
}
.stepsBody {
  display: grid;
  gap: 10px;
}
.stepItem {
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 10px 12px;
  background: #f8fafc;
}
.stepTitle {
  font-weight: 700;
  font-size: 14px;
  margin-bottom: 6px;
  color: var(--text);
}
.stepLine {
  display: grid;
  grid-template-columns: 44px 1fr;
  gap: 10px;
  margin-top: 6px;
  align-items: start;
}
.stepLabel {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
}
.stepText {
  font-size: 13px;
  line-height: 1.35;
  word-break: break-word;
}
.warn {
  margin-top: 10px;
  padding: 10px;
  border: 1px solid #f0c36d;
  background: #fff7e6;
  border-radius: 6px;
}
.schemeHeader {
  margin-top: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.schemeHeader .sectionHeading {
  margin: 0;
}
.schemeLoading {
  margin-top: 10px;
  color: #374151;
  font-weight: 600;
}
.schemeGrid {
  margin-top: 10px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.schemeGrid.schemeGrid--three {
  grid-template-columns: repeat(3, 1fr);
}
.schemeOptimalNote {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  background: color-mix(in srgb, var(--accent) 10%, var(--surface));
  border: 1px solid color-mix(in srgb, var(--accent) 28%, var(--line));
  font-size: 12px;
  font-weight: 700;
  color: #1e3a5f;
}
.schemeCard {
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface);
  padding: 14px;
}
.schemeCard.safe {
  background: color-mix(in srgb, var(--teal) 6%, var(--surface));
  border-color: color-mix(in srgb, var(--teal) 22%, var(--line));
}
.schemeCard.green {
  background: color-mix(in srgb, #059669 7%, var(--surface));
  border-color: color-mix(in srgb, #059669 24%, var(--line));
}
.schemeTop {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.schemeTitle {
  font-weight: 800;
}
.schemeTag {
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 999px;
  background: rgba(245, 158, 11, 0.16);
  color: #92400e;
  font-weight: 700;
  white-space: nowrap;
}
.schemeTag.safe {
  background: rgba(16, 185, 129, 0.16);
  color: #065f46;
}
.schemeTag.green {
  background: rgba(5, 150, 105, 0.18);
  color: #064e3b;
}
.schemeBody {
  margin-top: 10px;
}
.schemeKpis {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.schemeKpi {
  border: 1px solid rgba(17, 24, 39, 0.08);
  border-radius: 12px;
  padding: 10px;
  background: rgba(255, 255, 255, 0.9);
}
.schemeKpiLabel {
  color: #6b7280;
  font-size: 12px;
  font-weight: 700;
}
.schemeKpiValue {
  margin-top: 4px;
  font-size: 16px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}
.schemeKpiHint {
  margin-top: 2px;
  color: #6b7280;
  font-size: 12px;
  font-weight: 700;
}
.schemeDiff {
  margin-top: 10px;
  border: 1px solid rgba(17, 24, 39, 0.08);
  border-radius: 12px;
  padding: 10px;
  background: rgba(249, 250, 251, 0.8);
}
.schemeDiffLine {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  font-size: 12px;
  line-height: 1.35;
  color: #111827;
}
.schemeActions {
  margin-top: 10px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.schemeBtn {
  width: 100%;
  padding: 10px 12px;
  border-radius: 8px;
  background: #f8fafc;
  color: var(--text);
  border: 1px solid var(--line);
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}
.schemeBtn:hover:not(:disabled) {
  background: #f1f5f9;
}
.schemeBtn.primary {
  background: var(--accent);
  color: #fff;
  border-color: color-mix(in srgb, var(--accent) 88%, #1e1b4b);
}
.schemeBtn.primary:hover:not(:disabled) {
  background: var(--accent-hover);
}
.schemeEmpty {
  margin-top: 10px;
  color: #6b7280;
  font-weight: 700;
}
.toast {
  position: fixed;
  left: 50%;
  transform: translateX(-50%);
  bottom: calc(72px + env(safe-area-inset-bottom));
  background: rgba(0, 0, 0, 0.85);
  color: #fff;
  padding: 10px 12px;
  border-radius: 10px;
  max-width: calc(100vw - 32px);
  font-size: 14px;
  z-index: 50;
}
.bottomBar {
  display: none;
}

@media (max-width: 900px) {
  .grid {
    grid-template-columns: 1fr;
  }
  .panelContent--coeff .row {
    grid-template-columns: 1fr;
    align-items: start;
  }
  .panelContent--coeff .coeffLabel {
    justify-content: flex-start;
  }
  .panelContent--coeff .labelAnnot {
    text-align: left;
  }
  .kpiGrid {
    grid-template-columns: repeat(2, 1fr);
  }
  .midGrid {
    grid-template-columns: repeat(2, 1fr);
  }
  .schemeGrid {
    grid-template-columns: 1fr;
  }
  .schemeGrid.schemeGrid--three {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 520px) {
  .page {
    margin: 12px auto;
    padding: 0 12px;
    padding-left: calc(12px + env(safe-area-inset-left));
    padding-right: calc(12px + env(safe-area-inset-right));
    padding-bottom: calc(88px + env(safe-area-inset-bottom));
  }
  h2 {
    font-size: 18px;
    line-height: 1.2;
  }
  .stickyTop {
    margin-left: calc(-12px - env(safe-area-inset-left));
    margin-right: calc(-12px - env(safe-area-inset-right));
    padding-left: calc(12px + env(safe-area-inset-left));
    padding-right: calc(12px + env(safe-area-inset-right));
  }
  .resultsCard {
    padding: 16px;
  }
  .panelContent {
    padding: 4px 12px 14px;
  }
  .summary {
    padding: 12px 14px;
  }
  .row {
    grid-template-columns: 1fr;
    gap: 6px;
    align-items: start;
  }
  .row label {
    text-align: left;
  }
  .coeffLabel {
    justify-content: flex-start;
  }
  .labelAnnot {
    text-align: left;
  }
  .panelContent--coeff .row--coeff {
    gap: 10px;
    margin: 0 0 10px;
    padding: 12px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: rgba(248, 250, 252, 0.96);
  }
  .panelContent--coeff .coeffLabel {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
    width: 100%;
  }
  .panelContent--coeff .coeffSymbol {
    font-size: 15px;
    padding: 2px 0;
  }
  .panelContent--coeff .coeffSymbol .katex {
    font-size: 1.05em;
  }
  .panelContent--coeff .labelAnnot {
    width: 100%;
    font-size: 13px;
    line-height: 1.45;
    color: var(--text);
    font-weight: 600;
  }
  .panelContent--coeff input {
    font-size: 16px;
    min-height: 44px;
    padding: 10px 12px;
  }
  .panelContent--coeff .help {
    font-size: 11px;
    line-height: 1.35;
  }
  .panelContent--coeff .divider {
    margin: 10px 0 12px;
  }
  .panelContent--coeff .coeffSubheading {
    margin: 4px 0 8px;
    font-size: 14px;
  }
  .actions {
    display: none;
  }
  .error {
    margin-left: 0;
  }
  .kpiGrid {
    grid-template-columns: repeat(2, 1fr);
  }
  .midGrid {
    grid-template-columns: 1fr;
  }
  .midItem {
    grid-template-columns: 90px 1fr 56px;
  }
  .bottomBar {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 10px;
    padding: 10px 12px;
    padding-bottom: calc(10px + env(safe-area-inset-bottom));
    background: color-mix(in srgb, var(--surface) 92%, transparent);
    border-top: 1px solid var(--line);
    z-index: 40;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
  }
  .bottomBtn {
    width: 100%;
    padding: 12px 12px;
    border-radius: 10px;
    background: #f1f5f9;
    color: var(--text);
    border: 1px solid var(--line);
    font-weight: 600;
  }
  .bottomBtn.primary {
    background: var(--accent);
    color: #fff;
    border-color: color-mix(in srgb, var(--accent) 88%, #1e1b4b);
  }
}

@media (prefers-color-scheme: dark) {
  .page {
    --bg: #121620;
    --surface: #1a1f2c;
    --line: #2a3142;
    --line-strong: #3d4558;
    --text: #e8eaef;
    --text-muted: #94a3b8;
    --accent: #7c8ef5;
    --accent-hover: #98a5f7;
    --accent-soft: #242a3d;
    --accent-wash: #222838;
    --teal: #2dd4bf;
    --violet: #a78bfa;
    --amber: #fbbf24;
    --slate-num: #94a3b8;
    --c-bg: var(--surface);
    --c-border: var(--line);
    --c-text: var(--text);
    --c-muted: var(--text-muted);
    --c-accent: var(--accent);
    color: var(--text);
    background: var(--bg);
  }
  .page h2 {
    color: var(--text);
  }
  .stickyTop {
    background: color-mix(in srgb, var(--surface) 94%, transparent);
    border-bottom-color: var(--line);
  }
  .card {
    background: var(--surface);
    border-color: var(--line);
    box-shadow: none;
  }
  .summary {
    background: var(--surface);
  }
  details[open].panel > .summary {
    background: color-mix(in srgb, var(--accent) 10%, var(--surface));
    border-bottom-color: var(--line);
  }
  input,
  .select {
    background: #151a24;
    border-color: var(--line);
    color: var(--text);
  }
  input:focus,
  .select:focus {
    background: var(--surface);
  }
  .btnAux,
  .stepBtn {
    background: #222836;
    border-color: var(--line);
    color: var(--text-muted);
  }
  .btnAux:hover:not(:disabled),
  .stepBtn:hover {
    background: #2a3142;
    color: var(--text);
  }
  .langBtn {
    background: var(--surface);
    border-color: var(--line);
    color: var(--text-muted);
  }
  .langBtn:hover {
    background: var(--accent-soft);
    color: var(--accent);
  }
  .toolbarSep {
    background: var(--line);
  }
  .kpiCard--sub,
  .midItem,
  .stepItem,
  .schemeKpi,
  .panelContent--coeff .row--coeff {
    background: #151a24;
    border-color: var(--line);
  }
  .kpiCard {
    background: var(--surface);
  }
  .schemeCard {
    background: var(--surface);
  }
  .schemeDiff {
    background: #151a24;
    border-color: var(--line);
  }
  .schemeDiffLine {
    color: var(--text);
  }
  .checkBar {
    background: var(--accent-wash);
    border-color: var(--line);
  }
  .stepsDetails {
    background: var(--surface);
    border-color: var(--line);
  }
  .suggestionsBox {
    background: var(--accent-soft);
    border-color: color-mix(in srgb, var(--accent) 35%, var(--line));
  }
  .suggestionsHeading {
    color: var(--accent);
  }
  .bottomBar {
    background: color-mix(in srgb, var(--surface) 94%, transparent);
    border-top-color: var(--line);
  }
  .bottomBtn {
    background: #222836;
    color: var(--text);
    border-color: var(--line);
  }
  .bottomBtn.primary {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
}
</style>
