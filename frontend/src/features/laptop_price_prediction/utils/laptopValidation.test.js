import assert from 'node:assert/strict';
import test from 'node:test';
import { validateLaptopForm } from './laptopValidation.js';

const validLaptop = {
  brand: 'Dell',
  model: 'Inspiron 15',
  laptopType: 'Notebook',
  cpuFamily: 'Core i5',
  cpuGeneration: 11,
  ram: 8,
  storageType: 'SSD',
  ssdGb: 512,
  ssdGen: 'NVMe Gen 3',
  hddGb: 0,
  gpuRaw: 'Intel Iris Plus Graphics 640',
  screenSize: 15.6,
  os: 'Windows',
  ageYears: 3,
  condition: 'Good',
  batteryHealth: 85,
  warrantyMonths: 6,
  hasCharger: true,
  hasBill: true,
  priceNewInr: '',
};

const validAppleSilicon = {
  brand: 'Apple',
  model: 'MacBook Air',
  laptopType: 'Notebook',
  cpuFamily: 'Apple M2',
  cpuGeneration: '',
  ram: 64,
  storageType: 'SSD',
  ssdGb: 4096,
  ssdGen: 'NVMe Gen 4',
  hddGb: 0,
  gpuRaw: 'Apple Integrated GPU',
  screenSize: 13.6,
  os: 'macOS',
  ageYears: 2,
  condition: 'Like New',
  batteryHealth: 94,
  warrantyMonths: 0,
  hasCharger: true,
  hasBill: true,
  priceNewInr: '',
};

test('laptop validation accepts supported specifications with optional original price omitted', () => {
  assert.deepEqual(validateLaptopForm(validLaptop), {});
});

test('laptop validation accepts Apple M-series with 64GB RAM and 4TB NVMe Gen 4 SSD', () => {
  assert.deepEqual(validateLaptopForm(validAppleSilicon), {});
});

test('laptop validation accepts optional original price and hybrid storage', () => {
  assert.deepEqual(
    validateLaptopForm({
      ...validLaptop,
      ram: 128,
      storageType: 'SSD+HDD',
      ssdGb: 2048,
      ssdGen: 'NVMe Gen 5',
      hddGb: 1000,
      priceNewInr: 145000,
    }),
    {}
  );
});

test('laptop validation rejects impossible combos, invalid SSD gen, and non-market RAM/SSD sizes', () => {
  assert.ok(validateLaptopForm({ ...validAppleSilicon, cpuFamily: 'Core i3' }).cpuFamily);
  assert.ok(validateLaptopForm({ ...validAppleSilicon, cpuFamily: 'Ryzen 5' }).cpuFamily);
  assert.ok(validateLaptopForm({ ...validAppleSilicon, os: 'Windows' }).os);
  assert.ok(validateLaptopForm({ ...validAppleSilicon, ssdGen: 'SATA SSD' }).ssdGen);
  assert.ok(validateLaptopForm({ ...validLaptop, cpuFamily: 'Apple M1' }).cpuFamily);
  assert.ok(validateLaptopForm({ ...validLaptop, model: 'MacBook Air' }).model);
  assert.ok(validateLaptopForm({ ...validLaptop, ram: 14 }).ram);
  assert.ok(validateLaptopForm({ ...validLaptop, ssdGb: 300 }).ssdGb);
});
