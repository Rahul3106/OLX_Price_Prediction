import {
  getAllowedCpuFamilies,
  getAllowedCpuGenerations,
  getAllowedGpus,
  getAllowedHddOptions,
  getAllowedLaptopTypes,
  getAllowedModels,
  getAllowedOsOptions,
  getAllowedRamOptions,
  getAllowedScreenSizeOptions,
  getAllowedSsdGenOptions,
  getAllowedSsdOptions,
  getAllowedStorageTypes,
  isAppleSiliconCpu,
  laptopAgeOptions,
  laptopBrandOptions,
  laptopConditionOptions,
  laptopLimits,
  laptopWarrantyMonthOptions,
} from '../data/laptopOptions.js';

export const validateLaptopForm = (values) => {
  const errors = {};

  if (!laptopBrandOptions.includes(values.brand)) {
    errors.brand = 'Select a brand';
  }

  const allowedTypes = getAllowedLaptopTypes(values.brand);
  if (!allowedTypes.includes(values.laptopType)) {
    errors.laptopType = 'Select a valid laptop type';
  }

  const allowedModels = getAllowedModels(values.brand, values.laptopType);
  if (!allowedModels.includes(values.model)) {
    errors.model = values.brand ? 'Select a model' : 'Select a brand first';
  }

  const allowedCpus = getAllowedCpuFamilies(values.brand);
  if (!allowedCpus.includes(values.cpuFamily)) {
    errors.cpuFamily = 'Select a compatible processor';
  }

  if (!isAppleSiliconCpu(values.cpuFamily)) {
    const allowedGens = getAllowedCpuGenerations(values.brand, values.cpuFamily).map(
      (opt) => opt.value
    );
    if (!allowedGens.includes(Number(values.cpuGeneration))) {
      errors.cpuGeneration = 'Select CPU generation';
    }
  }

  const allowedRams = getAllowedRamOptions(values.brand, values.cpuFamily).map(
    (opt) => opt.value
  );
  if (!allowedRams.includes(Number(values.ram))) {
    errors.ram = 'Select a market RAM size';
  }

  const allowedStorageTypes = getAllowedStorageTypes(values.brand);
  if (!allowedStorageTypes.includes(values.storageType)) {
    errors.storageType = 'Select a valid storage type';
  }

  const allowedSsds = getAllowedSsdOptions(values.cpuFamily).map((opt) => opt.value);
  const allowedSsdGens = getAllowedSsdGenOptions(
    values.brand,
    values.cpuFamily,
    values.storageType
  ).map((opt) => opt.value);
  const allowedHdds = getAllowedHddOptions().map((opt) => opt.value);

  if (values.storageType === 'SSD' || values.storageType === 'SSD+HDD') {
    if (!allowedSsds.includes(Number(values.ssdGb))) {
      errors.ssdGb = 'Select SSD size';
    }
    if (!allowedSsdGens.includes(values.ssdGen)) {
      errors.ssdGen = 'Select SSD generation';
    }
  }
  if (values.storageType === 'HDD' || values.storageType === 'SSD+HDD') {
    if (!allowedHdds.includes(Number(values.hddGb))) {
      errors.hddGb = 'Select HDD size';
    }
  }

  const allowedScreens = getAllowedScreenSizeOptions(
    values.brand,
    values.cpuFamily
  ).map((opt) => opt.value);
  if (!allowedScreens.includes(Number(values.screenSize))) {
    errors.screenSize = 'Select screen size';
  }

  const allowedGpus = getAllowedGpus(
    values.brand,
    values.laptopType,
    values.cpuFamily
  );
  if (!allowedGpus.includes(values.gpuRaw)) {
    errors.gpuRaw = 'Select a compatible GPU';
  }

  const allowedOs = getAllowedOsOptions(values.brand);
  if (!allowedOs.includes(values.os)) {
    errors.os = 'Select a compatible operating system';
  }

  if (!laptopConditionOptions.includes(values.condition)) {
    errors.condition = 'Select the condition';
  }

  const allowedAges = laptopAgeOptions.map((opt) => opt.value);
  if (
    String(values.ageYears ?? '').trim() === '' ||
    !allowedAges.includes(Number(values.ageYears))
  ) {
    errors.ageYears = 'Select laptop age';
  }

  const allowedWarranty = laptopWarrantyMonthOptions.map((opt) => opt.value);
  if (
    String(values.warrantyMonths ?? '').trim() === '' ||
    !allowedWarranty.includes(Number(values.warrantyMonths))
  ) {
    errors.warrantyMonths = 'Select remaining warranty';
  }

  const checkFreeformNumber = (field, label, integer, { optional = false } = {}) => {
    const raw = String(values[field] ?? '').trim();
    const { min, max } = laptopLimits[field];

    if (raw === '') {
      if (!optional) {
        errors[field] = `Enter ${label}`;
      }
      return;
    }

    const number = Number(raw);
    if (!Number.isFinite(number)) {
      errors[field] = 'Enter a valid number';
    } else if (number < min || number > max) {
      errors[field] = `Enter a value between ${min} and ${max}`;
    } else if (integer && !Number.isInteger(number)) {
      errors[field] = 'Enter a whole number';
    }
  };

  checkFreeformNumber('batteryHealth', 'the battery health %', true);
  checkFreeformNumber('priceNewInr', 'the original price', false, { optional: true });

  if (typeof values.hasCharger !== 'boolean') {
    errors.hasCharger = 'Choose whether charger is included';
  }
  if (typeof values.hasBill !== 'boolean') {
    errors.hasBill = 'Choose whether original bill is available';
  }

  return errors;
};
