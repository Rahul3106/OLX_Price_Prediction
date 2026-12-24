import axios from 'axios';
import { validatePhoneForm } from '../utils/phoneValidation.js';

const normalizeBaseUrl = (value = '') => value.replace(/\/+$/, '');
const API_BASE_URL = normalizeBaseUrl(import.meta.env.VITE_API_BASE_URL || '');
const PHONE_PREDICT_URL = `${API_BASE_URL}/api/phone/predict`;
const PHONE_IMEI_LOOKUP_URL = `${API_BASE_URL}/api/phone/imei-lookup`;
const SERVER_DOWN_MESSAGE =
  'Unable to reach the prediction server. Make sure the Flask backend is running on port 5000.';

export const lookupPhoneImei = async (imei) => {
  try {
    const response = await axios.post(
      PHONE_IMEI_LOOKUP_URL,
      { imei: String(imei ?? '').trim() },
      { headers: { 'Content-Type': 'application/json' } }
    );
    const data = response.data;
    if (!data || !data.success) {
      throw new Error(data?.error || 'IMEI lookup failed.');
    }
    return data;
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
        : `IMEI lookup failed (HTTP ${error.response.status})`
    );
  }
};

export const predictPhonePrice = async (formValues) => {
  const errors = validatePhoneForm(formValues);
  if (Object.keys(errors).length > 0) {
    throw new Error(Object.values(errors)[0]);
  }

  const requestData = {
    brand: formValues.brand,
    model: formValues.model,
    age_years: Number(formValues.ageYears),
    ram_gb: Number(formValues.ram),
    storage_gb: Number(formValues.storage),
    display_hz: Number(formValues.displayHz),
    battery_health_pct: Number(formValues.batteryHealth),
    camera_mp: Number(formValues.cameraMp),
    condition: formValues.condition,
    screen_crack: formValues.screenCrack,
    box: formValues.box,
    charger: formValues.charger,
    invoice: formValues.invoice,
    warranty: formValues.warranty,
    network: formValues.network,
    repair_history: formValues.repairHistory,
  };

  if (formValues.launchYear !== '' && formValues.launchYear !== null && formValues.launchYear !== undefined) {
    requestData.launch_year = Number(formValues.launchYear);
  }
  if (
    formValues.launchPriceInr !== '' &&
    formValues.launchPriceInr !== null &&
    formValues.launchPriceInr !== undefined
  ) {
    requestData.launch_price_inr = Number(formValues.launchPriceInr);
  }

  try {
    const response = await axios.post(PHONE_PREDICT_URL, requestData, {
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
      estimated_launch_price:
        data.estimated_launch_price !== undefined && data.estimated_launch_price !== null
          ? Number(data.estimated_launch_price)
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
      throw new Error('Prediction API returned invalid price values.');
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
