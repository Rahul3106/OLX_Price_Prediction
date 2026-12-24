export const phoneBrandOptions = [
  'Apple',
  'Samsung',
  'OnePlus',
  'Google',
  'Xiaomi',
  'iQOO',
  'Vivo',
  'Oppo',
  'Realme',
  'Nothing',
  'Motorola',
];

export const phoneModelsByBrand = {
  Apple: ['iPhone 11', 'iPhone 12', 'iPhone 13', 'iPhone 14', 'iPhone 15', 'Other'],
  Samsung: ['Galaxy A54', 'Galaxy M35', 'Galaxy S21 FE', 'Galaxy S22', 'Galaxy S23', 'Other'],
  OnePlus: ['11R', '12', '9 Pro', 'Nord 3', 'Other'],
  Google: ['Pixel 7', 'Pixel 7a', 'Pixel 8', 'Other'],
  Xiaomi: ['Poco F5', 'Redmi Note 12 Pro', 'Redmi Note 13 Pro', 'Xiaomi 13 Pro', 'Other'],
  iQOO: ['12', 'Neo 9 Pro', 'Z9', 'Other'],
  Vivo: ['T3', 'V29', 'X90', 'Other'],
  Oppo: ['F25', 'Find X5', 'Reno 10', 'Other'],
  Realme: ['11 Pro+', 'GT Neo 3', 'Narzo 70', 'Other'],
  Nothing: ['Phone (1)', 'Phone (2)', 'Phone (2a)', 'Other'],
  Motorola: ['Edge 40', 'Edge 50 Pro', 'G84', 'Other'],
};

export const phoneRamOptions = [4, 6, 8, 12, 16].map((gb) => ({
  value: gb,
  label: `${gb} GB`,
}));

export const phoneStorageOptions = [64, 128, 256, 512].map((gb) => ({
  value: gb,
  label: `${gb} GB`,
}));

export const phoneDisplayHzOptions = [
  { value: 60, label: '60 Hz' },
  { value: 90, label: '90 Hz' },
  { value: 120, label: '120 Hz' },
];

export const phoneCameraMpOptions = [48, 50, 64, 108, 200].map((mp) => ({
  value: mp,
  label: `${mp} MP`,
}));

export const phoneNetworkOptions = ['4G', '5G'];
export const phoneConditionOptions = ['Excellent', 'Good', 'Fair', 'Poor'];
export const phoneRepairHistoryOptions = [
  'None',
  'Battery Replaced',
  'Screen Replaced',
  'Motherboard Repair',
];

export const phoneAgeOptions = Array.from({ length: 9 }, (_, year) => ({
  value: year,
  label: year === 0 ? 'Less than 1 year (0 yrs)' : year === 1 ? '1 year' : `${year} years`,
}));

export const phoneLimits = {
  batteryHealth: { min: 40, max: 100, unit: '%' },
  launchPriceInr: { min: 5000, max: 250000, unit: 'INR' },
};

export const initialPhoneFormState = {
  brand: '',
  model: '',
  ageYears: '',
  launchYear: '',
  ram: '',
  storage: '',
  network: '5G',
  displayHz: 120,
  cameraMp: 50,
  batteryHealth: '',
  condition: 'Good',
  screenCrack: 'No',
  repairHistory: 'None',
  box: 'Yes',
  charger: 'Yes',
  invoice: 'Yes',
  warranty: 'No',
  launchPriceInr: '',
};
