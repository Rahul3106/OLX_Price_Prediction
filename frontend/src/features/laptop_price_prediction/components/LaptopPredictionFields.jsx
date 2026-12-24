import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import FormControl from '@mui/material/FormControl';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormLabel from '@mui/material/FormLabel';
import Grid from '@mui/material/Grid';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import Typography from '@mui/material/Typography';
import LaptopNumberField from './LaptopNumberField.jsx';
import LaptopSelectField from './LaptopSelectField.jsx';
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
  laptopWarrantyMonthOptions,
} from '../data/laptopOptions.js';
import { tokens } from '../../../theme.js';

const SectionLabel = ({ title }) => (
  <Typography
    variant="overline"
    sx={{
      display: 'block',
      mb: 2,
      color: tokens.signalDark,
      fontSize: '0.68rem',
    }}
  >
    {title}
  </Typography>
);

const BooleanRadioCard = ({ label, caption, value, onChange }) => (
  <Box
    sx={{
      px: 2,
      py: 1.25,
      borderRadius: 2,
      border: `1px solid ${tokens.line}`,
      bgcolor: tokens.paperRaised,
    }}
  >
    <FormControl component="fieldset" fullWidth>
      <FormLabel sx={{ fontSize: '0.85rem', fontWeight: 600, color: 'text.primary' }}>
        {label}
      </FormLabel>
      <Typography variant="caption" color="text.secondary" sx={{ mb: 0.5 }}>
        {caption}
      </Typography>
      <RadioGroup
        row
        value={value ? 'yes' : 'no'}
        onChange={(event) => onChange(event.target.value === 'yes')}
      >
        <FormControlLabel value="yes" control={<Radio size="small" />} label="Yes" />
        <FormControlLabel value="no" control={<Radio size="small" />} label="No" />
      </RadioGroup>
    </FormControl>
  </Box>
);

const LaptopPredictionFields = ({ values, errors, handleChange, handleBooleanChange }) => {
  const laptopTypeOptions = getAllowedLaptopTypes(values.brand);
  const modelOptions = getAllowedModels(values.brand, values.laptopType);
  const osOptions = getAllowedOsOptions(values.brand);
  const cpuFamilyOptions = getAllowedCpuFamilies(values.brand);
  const cpuGenerationOptions = getAllowedCpuGenerations(values.brand, values.cpuFamily);
  const ramOptions = getAllowedRamOptions(values.brand, values.cpuFamily);
  const screenSizeOptions = getAllowedScreenSizeOptions(values.brand, values.cpuFamily);
  const storageTypeOptions = getAllowedStorageTypes(values.brand);
  const ssdOptions = getAllowedSsdOptions(values.cpuFamily);
  const ssdGenOptions = getAllowedSsdGenOptions(
    values.brand,
    values.cpuFamily,
    values.storageType
  );
  const hddOptions = getAllowedHddOptions();
  const gpuOptions = getAllowedGpus(
    values.brand,
    values.laptopType,
    values.cpuFamily
  );

  const appleSilicon = isAppleSiliconCpu(values.cpuFamily);
  const ssdDisabled = values.storageType === 'HDD';
  const hddDisabled = values.storageType === 'SSD';

  return (
    <Box>
      <SectionLabel title="Hardware & Display" />
      <Grid container spacing={2.5}>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="brand"
            label="Brand"
            options={laptopBrandOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="laptopType"
            label="Laptop Type"
            options={laptopTypeOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            disabled={laptopTypeOptions.length <= 1}
            helperText={
              values.brand === 'Apple' ||
              values.brand === 'Samsung' ||
              values.brand === 'Toshiba'
                ? `${values.brand} only offers Notebook models`
                : undefined
            }
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="model"
            label="Model"
            options={modelOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            disabled={!values.brand}
            helperText={!values.brand ? 'Select a brand first' : undefined}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="os"
            label="Operating System"
            options={osOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            disabled={osOptions.length <= 1}
            helperText={values.brand === 'Apple' ? 'Apple laptops run macOS' : undefined}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="cpuFamily"
            label="Processor"
            options={cpuFamilyOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            helperText={
              values.brand === 'Apple'
                ? 'Apple Silicon (M1–M4) or Intel Core i5/i7/i9'
                : undefined
            }
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="cpuGeneration"
            label="CPU Generation"
            options={cpuGenerationOptions}
            values={appleSilicon ? { ...values, cpuGeneration: '' } : values}
            errors={errors}
            handleChange={handleChange}
            disabled={appleSilicon || !values.cpuFamily}
            helperText={
              appleSilicon
                ? 'Not applicable for Apple Silicon'
                : !values.cpuFamily
                  ? 'Select a processor first'
                  : undefined
            }
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="ram"
            label="RAM"
            options={ramOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            helperText="Available market configurations (4–128 GB)"
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="screenSize"
            label="Screen Size"
            options={screenSizeOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
          />
        </Grid>
        <Grid item xs={12}>
          <LaptopSelectField
            field="gpuRaw"
            label="Graphics Card (GPU)"
            options={gpuOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            disabled={gpuOptions.length <= 1}
          />
        </Grid>
      </Grid>

      <Divider sx={{ my: 3.5 }} />

      <SectionLabel title="Storage Configuration" />
      <Grid container spacing={2.5}>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="storageType"
            label="Storage Type"
            options={storageTypeOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
            disabled={storageTypeOptions.length <= 1}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="ssdGen"
            label="SSD Generation"
            options={ssdGenOptions}
            values={ssdDisabled ? { ...values, ssdGen: '' } : values}
            errors={errors}
            handleChange={handleChange}
            disabled={ssdDisabled}
            helperText={ssdDisabled ? 'Not applicable for HDD-only' : 'SATA or NVMe PCIe Gen 3/4/5'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="ssdGb"
            label="SSD Size"
            options={ssdOptions}
            values={ssdDisabled ? { ...values, ssdGb: '' } : values}
            errors={errors}
            handleChange={handleChange}
            disabled={ssdDisabled}
            helperText={ssdDisabled ? 'Not used for HDD-only' : 'Market SSD sizes (up to 4 TB)'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="hddGb"
            label="HDD Size"
            options={hddOptions}
            values={hddDisabled ? { ...values, hddGb: '' } : values}
            errors={errors}
            handleChange={handleChange}
            disabled={hddDisabled}
            helperText={hddDisabled ? 'Not used for SSD-only' : 'Market HDD sizes'}
          />
        </Grid>
      </Grid>

      <Divider sx={{ my: 3.5 }} />

      <SectionLabel title="Condition, Usage & Extras" />
      <Grid container spacing={2.5}>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="condition"
            label="Condition"
            options={laptopConditionOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="ageYears"
            label="Laptop Age"
            options={laptopAgeOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopNumberField
            field="batteryHealth"
            label="Battery Health (%)"
            values={values}
            errors={errors}
            handleChange={handleChange}
            hint="Enter 10–100%"
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <LaptopSelectField
            field="warrantyMonths"
            label="Remaining Warranty"
            options={laptopWarrantyMonthOptions}
            values={values}
            errors={errors}
            handleChange={handleChange}
          />
        </Grid>
        <Grid item xs={12}>
          <LaptopNumberField
            field="priceNewInr"
            label="Original Purchase Price (Optional)"
            values={values}
            errors={errors}
            handleChange={handleChange}
            hint="Optional (INR) — if omitted, component-based new price is estimated automatically"
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <BooleanRadioCard
            label="Original Charger"
            caption="Included with laptop"
            value={values.hasCharger}
            onChange={handleBooleanChange('hasCharger')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <BooleanRadioCard
            label="Purchase Bill"
            caption="Original invoice available"
            value={values.hasBill}
            onChange={handleBooleanChange('hasBill')}
          />
        </Grid>
      </Grid>
    </Box>
  );
};

export default LaptopPredictionFields;
