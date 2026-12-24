import axios from 'axios';
import {
  appleSiliconGenerations,
  isAppleSiliconCpu,
} from '../data/laptopOptions.js';

const normalizeBaseUrl = (value = '') => value.replace(/\/+$/, '');
const API_BASE_URL = normalizeBaseUrl(import.meta.env.VITE_API_BASE_URL || '');
const LAPTOP_PREDICT_URL = `${API_BASE_URL}/api/predict/laptop`;
const SERVER_DOWN_MESSAGE =
  'Unable to reach the prediction server. Make sure the Flask backend is running on port 5000.';

export const predictLaptopPrice = async (formValues) => {
  const cpuGeneration = isAppleSiliconCpu(formValues.cpuFamily)
    ? appleSiliconGenerations[formValues.cpuFamily]
    : Number(formValues.cpuGeneration);

  const requestData = {
    brand: formValues.brand,
    model: formValues.model,
    laptop_type: formValues.laptopType,
    cpu_family: formValues.cpuFamily,
    cpu_generation: cpuGeneration,
    ram_gb: Number(formValues.ram),
    storage_type: formValues.storageType,
    ssd_gb: formValues.storageType === 'HDD' ? 0 : Number(formValues.ssdGb),
    ssd_gen: formValues.storageType === 'HDD' ? 'None' : formValues.ssdGen,
    hdd_gb: formValues.storageType === 'SSD' ? 0 : Number(formValues.hddGb),
    gpu_raw: formValues.gpuRaw,
    screen_inches: Number(formValues.screenSize),
    os: formValues.os,
    age_years: Number(formValues.ageYears),
    condition: formValues.condition,
    battery_health_pct: Number(formValues.batteryHealth),
    has_charger: Boolean(formValues.hasCharger),
    has_bill: Boolean(formValues.hasBill),
    warranty_months_left: Number(formValues.warrantyMonths),
  };

  if (
    formValues.priceNewInr !== '' &&
    formValues.priceNewInr !== null &&
    formValues.priceNewInr !== undefined
  ) {
    requestData.price_new_inr = Number(formValues.priceNewInr);
  }

  try {
    const response = await axios.post(LAPTOP_PREDICT_URL, requestData, {
      headers: { 'Content-Type': 'application/json' },
    });
    const data = response.data;

    if (!data || !data.success) {
      throw new Error(data?.error || 'Prediction API returned an invalid response.');
    }

    const prediction = {
      predicted_price: Number(data.predicted_price),
      lower_bound: Number(data.lower_bound),
      upper_bound: Number(data.upper_bound),
      estimated_new_price:
        data.estimated_new_price !== undefined && data.estimated_new_price !== null
          ? Number(data.estimated_new_price)
          : null,
    };

    if (
      !Number.isFinite(prediction.predicted_price) ||
      !Number.isFinite(prediction.lower_bound) ||
      !Number.isFinite(prediction.upper_bound) ||
      prediction.predicted_price < 0 ||
      prediction.lower_bound < 0 ||
      prediction.upper_bound < 0 ||
      prediction.lower_bound > prediction.predicted_price ||
      prediction.predicted_price > prediction.upper_bound
    ) {
      throw new Error('Prediction API returned an invalid price.');
    }

    return prediction;
  } catch (error) {
    if (!axios.isAxiosError(error)) {
      throw error;
    }
    if (!error.response) {
      throw new Error(SERVER_DOWN_MESSAGE);
    }
    const message = error.response.data?.error;
    throw new Error(
      typeof message === 'string'
        ? message
        : `Prediction request failed (HTTP ${error.response.status})`
    );
  }
};
