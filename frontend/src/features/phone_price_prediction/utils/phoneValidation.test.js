import assert from 'node:assert/strict';
import test from 'node:test';
import { validatePhoneForm } from './phoneValidation.js';

const validPhone = {
  brand: 'Apple',
  model: 'iPhone 13',
  ageYears: 3,
  ram: 4,
  storage: 128,
  network: '5G',
  displayHz: 60,
  cameraMp: 48,
  batteryHealth: 85,
  condition: 'Good',
  screenCrack: 'No',
  repairHistory: 'None',
  box: 'Yes',
  charger: 'Yes',
  invoice: 'Yes',
  warranty: 'No',
  launchPriceInr: '',
};

test('phone validation accepts supported specifications', () => {
  assert.deepEqual(validatePhoneForm(validPhone), {});
});

test('phone validation rejects mismatched models and out-of-range battery health', () => {
  assert.ok(validatePhoneForm({ ...validPhone, model: 'Galaxy S23' }).model);
  assert.ok(validatePhoneForm({ ...validPhone, batteryHealth: 20 }).batteryHealth);
  assert.ok(validatePhoneForm({ ...validPhone, ram: 10 }).ram);
});
