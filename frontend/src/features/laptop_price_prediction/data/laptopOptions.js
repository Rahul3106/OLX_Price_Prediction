export const laptopBrandOptions = [
  'HP',
  'Dell',
  'Lenovo',
  'Asus',
  'Acer',
  'MSI',
  'Apple',
  'Samsung',
  'Toshiba',
];

export const laptopModelsByBrandAndType = {
  HP: {
    Notebook: ['250 G7', 'EliteBook 840', 'Envy 13', 'Pavilion 15', 'ProBook 450', 'Other'],
    Gaming: ['Pavilion 15', 'Other'],
  },
  Dell: {
    Notebook: ['Inspiron 15', 'Inspiron 3567', 'Latitude 5490', 'Vostro 3580', 'XPS 13', 'Other'],
    Gaming: ['Inspiron 15', 'Other'],
  },
  Lenovo: {
    Notebook: ['IdeaPad 330', 'ThinkPad E14', 'ThinkPad T480', 'V15', 'Other'],
    Gaming: ['Legion Y540', 'Other'],
  },
  Asus: {
    Notebook: ['VivoBook 15', 'X541UA', 'ZenBook 14', 'Other'],
    Gaming: ['TUF Gaming', 'Other'],
  },
  Acer: {
    Notebook: ['Aspire 5', 'Extensa 15', 'Swift 3', 'Other'],
    Gaming: ['Nitro 5', 'Other'],
  },
  MSI: {
    Notebook: ['Modern 14', 'Other'],
    Gaming: ['GF63', 'GL63', 'Other'],
  },
  Apple: {
    Notebook: [
      'MacBook Air',
      'MacBook Pro 13',
      'MacBook Pro 14',
      'MacBook Pro 15',
      'MacBook Pro 16',
      'Other',
    ],
  },
  Samsung: {
    Notebook: ['Galaxy Book', 'Notebook 9', 'Other'],
  },
  Toshiba: {
    Notebook: ['Portege Z30', 'Satellite C50', 'Other'],
  },
};

export const appleSiliconGenerations = {
  'Apple M1': 11,
  'Apple M2': 12,
  'Apple M3': 13,
  'Apple M4': 14,
};

const appleCpuOptions = [
  'Apple M1',
  'Apple M2',
  'Apple M3',
  'Apple M4',
  'Core i5',
  'Core i7',
  'Core i9',
];

const nonAppleCpuOptions = [
  'Core i3',
  'Core i5',
  'Core i7',
  'Core i9',
  'Ryzen 3',
  'Ryzen 5',
  'Ryzen 7',
  'Ryzen 9',
];

const intelIntegratedGpuOptions = [
  'Intel Iris Plus Graphics 640',
  'Intel UHD Graphics 620',
  'Intel HD Graphics 620',
];

const gamingDedicatedGpuOptions = [
  'Nvidia GeForce RTX 4060',
  'Nvidia GeForce RTX 4050',
  'Nvidia GeForce RTX 3060',
  'Nvidia GeForce RTX 3050',
  'Nvidia GeForce GTX 1650',
  'Nvidia GeForce GTX 1050',
  'Nvidia GeForce MX150',
  'AMD Radeon RX 560',
];

export const laptopConditionOptions = ['Like New', 'Good', 'Fair', 'Poor'];

export const laptopAgeOptions = Array.from({ length: 16 }, (_, year) => ({
  value: year,
  label: year === 0 ? 'Less than 1 year (0 yrs)' : year === 1 ? '1 year' : `${year} years`,
}));

export const laptopWarrantyMonthOptions = [
  { value: 0, label: 'No warranty (0 months)' },
  { value: 1, label: '1 month' },
  { value: 2, label: '2 months' },
  { value: 3, label: '3 months' },
  { value: 6, label: '6 months' },
  { value: 9, label: '9 months' },
  { value: 12, label: '12 months (1 year)' },
  { value: 18, label: '18 months' },
  { value: 24, label: '24 months (2 years)' },
  { value: 36, label: '36 months (3 years)' },
];

export const isAppleSiliconCpu = (cpuFamily) =>
  Object.prototype.hasOwnProperty.call(appleSiliconGenerations, cpuFamily);

export const getAllowedLaptopTypes = (brand) => {
  if (!brand || !laptopModelsByBrandAndType[brand]) {
    return ['Notebook', 'Gaming'];
  }
  return Object.keys(laptopModelsByBrandAndType[brand]);
};

export const getAllowedModels = (brand, laptopType) => {
  const brandEntry = laptopModelsByBrandAndType[brand];
  if (!brandEntry) {
    return [];
  }
  return brandEntry[laptopType] || brandEntry[Object.keys(brandEntry)[0]] || [];
};

export const getAllowedOsOptions = (brand) =>
  brand === 'Apple' ? ['macOS'] : ['Windows', 'Linux'];

export const getAllowedCpuFamilies = (brand) =>
  brand === 'Apple' ? appleCpuOptions : nonAppleCpuOptions;

export const getAllowedStorageTypes = (brand) =>
  brand === 'Apple' ? ['SSD'] : ['SSD', 'SSD+HDD', 'HDD'];

export const getAllowedCpuGenerations = (brand, cpuFamily) => {
  if (isAppleSiliconCpu(cpuFamily)) {
    return [];
  }
  let min = 4;
  let max = 14;
  if (brand === 'Apple') {
    min = 4;
    max = 10;
  } else if (cpuFamily?.startsWith('Ryzen')) {
    min = 1;
    max = 8;
  }
  const options = [];
  for (let gen = max; gen >= min; gen -= 1) {
    options.push({ value: gen, label: `${gen}th Gen` });
  }
  return options;
};

export const getAllowedRamOptions = (brand, cpuFamily) => {
  const sizes = isAppleSiliconCpu(cpuFamily)
    ? [8, 16, 24, 32, 36, 48, 64, 96, 128]
    : brand === 'Apple'
      ? [8, 16, 32, 64]
      : [4, 8, 12, 16, 24, 32, 64, 128];
  return sizes.map((gb) => ({ value: gb, label: `${gb} GB` }));
};

export const getAllowedSsdOptions = (cpuFamily) => {
  const sizes = isAppleSiliconCpu(cpuFamily)
    ? [256, 512, 1024, 2048, 4096]
    : [128, 256, 512, 1024, 2048, 4096];
  return sizes.map((gb) => ({
    value: gb,
    label: gb >= 1024 ? `${gb / 1024} TB (${gb} GB)` : `${gb} GB`,
  }));
};

export const getAllowedSsdGenOptions = (brand, cpuFamily, storageType) => {
  if (storageType === 'HDD') {
    return [];
  }
  if (isAppleSiliconCpu(cpuFamily)) {
    return [
      { value: 'NVMe Gen 4', label: 'NVMe Gen 4 (PCIe 4.0)' },
      { value: 'NVMe Gen 3', label: 'NVMe Gen 3 (PCIe 3.0)' },
    ];
  }
  if (brand === 'Apple') {
    return [
      { value: 'NVMe Gen 3', label: 'NVMe Gen 3 (PCIe 3.0)' },
      { value: 'SATA SSD', label: 'SATA SSD' },
    ];
  }
  return [
    { value: 'NVMe Gen 5', label: 'NVMe Gen 5 (PCIe 5.0)' },
    { value: 'NVMe Gen 4', label: 'NVMe Gen 4 (PCIe 4.0)' },
    { value: 'NVMe Gen 3', label: 'NVMe Gen 3 (PCIe 3.0)' },
    { value: 'SATA SSD', label: 'SATA SSD' },
  ];
};

export const getAllowedHddOptions = () => [
  { value: 500, label: '500 GB' },
  { value: 1000, label: '1 TB (1000 GB)' },
  { value: 2000, label: '2 TB (2000 GB)' },
];

export const getAllowedScreenSizeOptions = (brand, cpuFamily) => {
  const sizes = isAppleSiliconCpu(cpuFamily)
    ? [13.3, 13.6, 14.2, 16.2]
    : brand === 'Apple'
      ? [13.3, 15.6]
      : [11.6, 13.3, 14.0, 15.6, 17.3];
  return sizes.map((inch) => ({ value: inch, label: `${inch} inch` }));
};

export const getAllowedGpus = (brand, laptopType, cpuFamily) => {
  if (isAppleSiliconCpu(cpuFamily)) {
    return ['Apple Integrated GPU'];
  }
  if (brand !== 'Apple' && laptopType === 'Gaming') {
    return gamingDedicatedGpuOptions;
  }
  if (cpuFamily?.startsWith('Ryzen')) {
    return ['AMD Radeon Graphics'];
  }
  return intelIntegratedGpuOptions;
};

// Inclusive limits; keep these aligned with validation in backend/main.py.
export const laptopLimits = {
  batteryHealth: { min: 10, max: 100, unit: '%' },
  priceNewInr: { min: 10000, max: 500000, unit: 'INR' },
};

export const initialLaptopFormState = {
  brand: '',
  model: '',
  laptopType: 'Notebook',
  cpuFamily: '',
  cpuGeneration: '',
  ram: '',
  storageType: 'SSD',
  ssdGb: '',
  ssdGen: 'NVMe Gen 4',
  hddGb: 0,
  gpuRaw: '',
  screenSize: '',
  os: 'Windows',
  ageYears: '',
  condition: 'Good',
  batteryHealth: '',
  warrantyMonths: 0,
  hasCharger: true,
  hasBill: false,
  priceNewInr: '',
};
