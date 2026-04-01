CREATE DATABASE IF NOT EXISTS rc_jacket_calc
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE rc_jacket_calc;

CREATE TABLE IF NOT EXISTS calc_records (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,

  b0_mm DOUBLE NOT NULL,
  h0_mm DOUBLE NOT NULL,
  b1_mm DOUBLE NOT NULL,
  h1_mm DOUBLE NOT NULL,

  fck_old_mpa DOUBLE NOT NULL,
  fck_new_mpa DOUBLE NOT NULL,

  cover_old_mm DOUBLE NOT NULL,
  cover_new_mm DOUBLE NOT NULL,
  stirrup_dia_mm DOUBLE NOT NULL,

  rebar_old JSON NOT NULL,
  rebar_new JSON NOT NULL,

  member_length_m DOUBLE NOT NULL,

  price_conc_yuan_per_m3 DOUBLE NOT NULL,
  price_steel_yuan_per_kg DOUBLE NOT NULL,

  coeff JSON NOT NULL,

  m_capacity_knm DOUBLE NOT NULL,
  add_conc_m3 DOUBLE NOT NULL,
  add_steel_kg DOUBLE NOT NULL,
  cost_total_yuan DOUBLE NOT NULL,

  result_details JSON NOT NULL,

  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
