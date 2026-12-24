import {
  phoneAgeOptions,
  phoneBrandOptions,
  phoneCameraMpOptions,
  phoneConditionOptions,
  phoneDisplayHzOptions,
  phoneLimits,
  phoneModelsByBrand,
  phoneNetworkOptions,
  phoneRamOptions,
  phoneRepairHistoryOptions,
  phoneStorageOptions,
} from '../data/phoneOptions.js';

export const validatePhoneForm = (values) => {
  const errors = {};

  if (!phoneBrandOptions.includes(values.brand)) {
    errors.brand = 'Select a brand';
  }

  const validModels = phoneModelsByBrand[values.brand] || [];
  if (!validModels.includes(values.model)) {
    errors.model = values.brand ? 'Select a model' : 'Select a brand first';
  }

  if (
    String(values.ageYears ?? '').trim() === '' ||
    !phoneAgeOptions.some((opt) => opt.value === Number(values.ageYears))
  ) {
    errors.ageYears = 'Select phone age';
  }

  if (!phoneRamOptions.some((opt) => opt.value === Number(values.ram))) {
    errors.ram = 'Select RAM';
  }

  if (!phoneStorageOptions.some((opt) => opt.value === Number(values.storage))) {
    errors.storage = 'Select storage';
  }

  if (!phoneNetworkOptions.includes(values.network)) {
    errors.network = 'Select network type';
  }

  if (!phoneDisplayHzOptions.some((opt) => opt.value === Number(values.displayHz))) {
    errors.displayHz = 'Select refresh rate';
  }

  if (!phoneCameraMpOptions.some((opt) => opt.value === Number(values.cameraMp))) {
    errors.cameraMp = 'Select main camera MP';
  }

  if (!phoneConditionOptions.includes(values.condition)) {
    errors.condition = 'Select condition';
  }

  if (!phoneRepairHistoryOptions.includes(values.repairHistory)) {
    errors.repairHistory = 'Select repair history';
  }

  for (const field of ['screenCrack', 'box', 'charger', 'invoice', 'warranty']) {
    if (!['Yes', 'No'].includes(values[field])) {
      errors[field] = 'Select Yes or No';
    }
  }

  const checkNumber = (field, label, integer, { optional = false } = {}) => {
    const raw = String(values[field] ?? '').trim();
    const { min, max } = phoneLimits[field];
    if (raw === '') {
      if (!optional) {
        errors[field] = `Enter ${label}`;
      }
      return;
    }
    const num = Number(raw);
    if (!Number.isFinite(num)) {
      errors[field] = 'Enter a valid number';
    } else if (num < min || num > max) {
      errors[field] = `Enter a value between ${min} and ${max}`;
    } else if (integer && !Number.isInteger(num)) {
      errors[field] = 'Enter a whole number';
    }
  };

  checkNumber('batteryHealth', 'battery health %', true);
  checkNumber('launchPriceInr', 'launch price', false, { optional: true });

  return errors;
};
