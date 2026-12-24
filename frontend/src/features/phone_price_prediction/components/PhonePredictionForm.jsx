import { useState } from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import Stack from '@mui/material/Stack';
import InsightsRoundedIcon from '@mui/icons-material/InsightsRounded';
import { initialPhoneFormState, phoneModelsByBrand } from '../data/phoneOptions.js';
import { lookupPhoneImei } from '../services/phonePrediction.js';
import { validatePhoneForm } from '../utils/phoneValidation.js';
import PhonePredictionFields from './PhonePredictionFields.jsx';
import FormSectionHeading from '../../../components/FormSectionHeading.jsx';
import { tokens } from '../../../theme.js';

const PhonePredictionForm = ({ onSubmit, isSubmitting }) => {
  const [values, setValues] = useState(initialPhoneFormState);
  const [errors, setErrors] = useState({});
  const [imei, setImei] = useState('');
  const [imeiLoading, setImeiLoading] = useState(false);
  const [imeiStatus, setImeiStatus] = useState(null);

  const handleChange = (field) => (event) => {
    const { value } = event.target;
    setValues((previous) => {
      const next = { ...previous, [field]: value };
      if (field === 'brand') {
        const allowedModels = phoneModelsByBrand[value] || [];
        if (!allowedModels.includes(previous.model)) {
          next.model = '';
        }
      }
      if (field === 'ageYears') {
        next.launchYear = value === '' ? '' : 2026 - Number(value);
      }
      return next;
    });
    setErrors((previous) => {
      const nextErrors = { ...previous, [field]: undefined };
      if (field === 'brand') {
        nextErrors.model = undefined;
      }
      return nextErrors;
    });
  };

  const handleImeiLookup = async (overrideImei) => {
    const targetImei = (overrideImei ?? imei).trim();
    if (!targetImei) {
      setImeiStatus({
        severity: 'warning',
        message: 'Enter a 15-digit IMEI number first.',
      });
      return;
    }

    setImeiLoading(true);
    setImeiStatus(null);
    try {
      const result = await lookupPhoneImei(targetImei);
      if (!result.found || !result.specs) {
        setImeiStatus({
          severity: 'info',
          message:
            result.message ||
            'IMEI is valid, but specs were not matched automatically. Please select your phone model below.',
        });
        return;
      }

      const { specs } = result;
      setValues((previous) => ({
        ...previous,
        brand: specs.brand,
        model: specs.model,
        ram: specs.ram_gb,
        storage: specs.storage_gb,
        network: specs.network,
        displayHz: specs.display_hz,
        cameraMp: specs.camera_mp,
        ageYears: specs.age_years,
        launchYear: specs.launch_year,
        launchPriceInr: specs.launch_price_inr ?? previous.launchPriceInr,
      }));
      setErrors({});
      const detectedName = result.raw_device || `${specs.brand} ${specs.model}`;
      const noticeSuffix = result.api_notice ? ` (Live API note: ${result.api_notice})` : '';
      setImeiStatus({
        severity: 'success',
        message: `Auto-filled ${detectedName} (${specs.ram_gb} GB / ${specs.storage_gb} GB) via ${result.source}. Verify condition & battery below.${noticeSuffix}`,
      });
    } catch (error) {
      setImeiStatus({
        severity: 'error',
        message: error.message || 'Could not look up this IMEI.',
      });
    } finally {
      setImeiLoading(false);
    }
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    const nextErrors = validatePhoneForm(values);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      return;
    }

    onSubmit({
      ...values,
      ageYears: Number(values.ageYears),
      ram: Number(values.ram),
      storage: Number(values.storage),
      displayHz: Number(values.displayHz),
      cameraMp: Number(values.cameraMp),
      batteryHealth: Number(values.batteryHealth),
      launchPriceInr:
        String(values.launchPriceInr ?? '').trim() === ''
          ? ''
          : Number(values.launchPriceInr),
    });
  };

  return (
    <Box component="form" onSubmit={handleSubmit} noValidate>
      <FormSectionHeading title="Tell us about your phone" />
      <PhonePredictionFields
        values={values}
        errors={errors}
        handleChange={handleChange}
        imei={imei}
        onImeiChange={setImei}
        onImeiLookup={handleImeiLookup}
        imeiLoading={imeiLoading}
        imeiStatus={imeiStatus}
      />
      <Stack direction="row" justifyContent="flex-end" sx={{ mt: 4 }}>
        <Button
          type="submit"
          size="large"
          variant="contained"
          disabled={isSubmitting}
          startIcon={
            isSubmitting ? (
              <CircularProgress size={18} color="inherit" />
            ) : (
              <InsightsRoundedIcon />
            )
          }
          sx={{
            bgcolor: tokens.signal,
            color: '#04211F',
            '&:hover': { bgcolor: tokens.signalDark },
            px: 4,
            width: { xs: '100%', sm: 'auto' },
          }}
        >
          {isSubmitting ? 'Analyzing…' : 'Predict Price'}
        </Button>
      </Stack>
    </Box>
  );
};

export default PhonePredictionForm;
