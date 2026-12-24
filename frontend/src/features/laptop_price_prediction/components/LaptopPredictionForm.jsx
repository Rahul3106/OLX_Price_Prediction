import { useState } from 'react';

import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import Stack from '@mui/material/Stack';

import InsightsRoundedIcon from '@mui/icons-material/InsightsRounded';

import {
  appleSiliconGenerations,
  getAllowedCpuFamilies,
  getAllowedCpuGenerations,
  getAllowedGpus,
  getAllowedLaptopTypes,
  getAllowedModels,
  getAllowedOsOptions,
  getAllowedRamOptions,
  getAllowedScreenSizeOptions,
  getAllowedSsdGenOptions,
  getAllowedSsdOptions,
  getAllowedStorageTypes,
  initialLaptopFormState,
  isAppleSiliconCpu,
} from '../data/laptopOptions.js';
import { validateLaptopForm } from '../utils/laptopValidation.js';

import LaptopPredictionFields from './LaptopPredictionFields.jsx';
import FormSectionHeading from '../../../components/FormSectionHeading.jsx';
import { tokens } from '../../../theme.js';

const reconcileDependentFields = (draft) => {
  const next = { ...draft };

  const allowedTypes = getAllowedLaptopTypes(next.brand);
  if (!allowedTypes.includes(next.laptopType)) {
    next.laptopType = allowedTypes[0];
  }

  const allowedModels = getAllowedModels(next.brand, next.laptopType);
  if (!allowedModels.includes(next.model)) {
    next.model = '';
  }

  const allowedOs = getAllowedOsOptions(next.brand);
  if (!allowedOs.includes(next.os)) {
    next.os = allowedOs[0];
  }

  const allowedCpus = getAllowedCpuFamilies(next.brand);
  if (!allowedCpus.includes(next.cpuFamily)) {
    next.cpuFamily = '';
  }

  if (isAppleSiliconCpu(next.cpuFamily)) {
    next.cpuGeneration = appleSiliconGenerations[next.cpuFamily];
  } else {
    const allowedGens = getAllowedCpuGenerations(next.brand, next.cpuFamily).map(
      (opt) => opt.value
    );
    if (next.cpuGeneration !== '' && !allowedGens.includes(Number(next.cpuGeneration))) {
      next.cpuGeneration = '';
    }
  }

  const allowedRams = getAllowedRamOptions(next.brand, next.cpuFamily).map(
    (opt) => opt.value
  );
  if (next.ram !== '' && !allowedRams.includes(Number(next.ram))) {
    next.ram = '';
  }

  const allowedScreens = getAllowedScreenSizeOptions(next.brand, next.cpuFamily).map(
    (opt) => opt.value
  );
  if (next.screenSize !== '' && !allowedScreens.includes(Number(next.screenSize))) {
    next.screenSize = '';
  }

  const allowedStorage = getAllowedStorageTypes(next.brand);
  if (!allowedStorage.includes(next.storageType)) {
    next.storageType = allowedStorage[0];
  }

  const allowedSsds = getAllowedSsdOptions(next.cpuFamily).map((opt) => opt.value);
  if (next.storageType === 'HDD') {
    next.ssdGb = 0;
    next.ssdGen = 'None';
  } else {
    if (next.ssdGb !== '' && !allowedSsds.includes(Number(next.ssdGb))) {
      next.ssdGb = '';
    }
    const allowedSsdGens = getAllowedSsdGenOptions(
      next.brand,
      next.cpuFamily,
      next.storageType
    ).map((opt) => opt.value);
    if (!allowedSsdGens.includes(next.ssdGen)) {
      next.ssdGen = allowedSsdGens[0] || '';
    }
  }

  if (next.storageType === 'SSD') {
    next.hddGb = 0;
  } else if (next.hddGb === 0) {
    next.hddGb = '';
  }

  const allowedGpus = getAllowedGpus(next.brand, next.laptopType, next.cpuFamily);
  if (!allowedGpus.includes(next.gpuRaw)) {
    next.gpuRaw = allowedGpus.length === 1 ? allowedGpus[0] : '';
  }

  return next;
};

const LaptopPredictionForm = ({ onSubmit, isSubmitting }) => {
  const [values, setValues] = useState(initialLaptopFormState);
  const [errors, setErrors] = useState({});

  const handleChange = (field) => (event) => {
    const { value } = event.target;

    setValues((prev) => {
      const updated = {
        ...prev,
        [field]: value,
      };
      if (field === 'cpuFamily' && isAppleSiliconCpu(prev.cpuFamily) && !isAppleSiliconCpu(value)) {
        updated.cpuGeneration = '';
      }
      return reconcileDependentFields(updated);
    });

    setErrors((prev) => {
      const nextErrors = {
        ...prev,
        [field]: undefined,
      };
      if (field === 'brand' || field === 'laptopType') {
        nextErrors.model = undefined;
        nextErrors.laptopType = undefined;
        nextErrors.cpuFamily = undefined;
        nextErrors.cpuGeneration = undefined;
        nextErrors.ram = undefined;
        nextErrors.screenSize = undefined;
        nextErrors.gpuRaw = undefined;
        nextErrors.os = undefined;
        nextErrors.storageType = undefined;
        nextErrors.ssdGb = undefined;
        nextErrors.ssdGen = undefined;
        nextErrors.hddGb = undefined;
      }
      if (field === 'cpuFamily') {
        nextErrors.cpuGeneration = undefined;
        nextErrors.ram = undefined;
        nextErrors.screenSize = undefined;
        nextErrors.ssdGb = undefined;
        nextErrors.ssdGen = undefined;
        nextErrors.gpuRaw = undefined;
      }
      if (field === 'storageType') {
        nextErrors.ssdGb = undefined;
        nextErrors.ssdGen = undefined;
        nextErrors.hddGb = undefined;
      }
      return nextErrors;
    });
  };

  const handleBooleanChange = (field) => (checked) => {
    setValues((prev) => ({
      ...prev,
      [field]: Boolean(checked),
    }));
    setErrors((prev) => ({
      ...prev,
      [field]: undefined,
    }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();

    const nextErrors = validateLaptopForm(values);

    setErrors(nextErrors);

    if (Object.keys(nextErrors).length > 0) {
      return;
    }

    const formattedValues = {
      ...values,
      cpuGeneration: isAppleSiliconCpu(values.cpuFamily)
        ? appleSiliconGenerations[values.cpuFamily]
        : Number(values.cpuGeneration),
      ram: Number(values.ram),
      ssdGb: values.storageType === 'HDD' ? 0 : Number(values.ssdGb),
      hddGb: values.storageType === 'SSD' ? 0 : Number(values.hddGb),
      screenSize: Number(values.screenSize),
      ageYears: Number(values.ageYears),
      batteryHealth: Number(values.batteryHealth),
      warrantyMonths: Number(values.warrantyMonths),
      hasCharger: Boolean(values.hasCharger),
      hasBill: Boolean(values.hasBill),
      priceNewInr:
        String(values.priceNewInr ?? '').trim() === ''
          ? ''
          : Number(values.priceNewInr),
    };

    onSubmit(formattedValues);
  };

  return (
    <Box component="form" onSubmit={handleSubmit} noValidate>
      <FormSectionHeading title="Tell us about your laptop" />
      <LaptopPredictionFields
        values={values}
        errors={errors}
        handleChange={handleChange}
        handleBooleanChange={handleBooleanChange}
      />

      <Stack
        direction="row"
        justifyContent="flex-end"
        sx={{ mt: 4 }}
      >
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
            '&:hover': {
              bgcolor: tokens.signalDark,
            },
            px: 4,
            width: {
              xs: '100%',
              sm: 'auto',
            },
          }}
        >
          {isSubmitting ? 'Analyzing…' : 'Predict Price'}
        </Button>
      </Stack>
    </Box>
  );
};

export default LaptopPredictionForm;
