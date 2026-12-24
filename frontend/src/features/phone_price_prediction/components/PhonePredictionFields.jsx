import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import CircularProgress from '@mui/material/CircularProgress';
import Divider from '@mui/material/Divider';
import FormControl from '@mui/material/FormControl';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormLabel from '@mui/material/FormLabel';
import Grid from '@mui/material/Grid';
import InputAdornment from '@mui/material/InputAdornment';
import MenuItem from '@mui/material/MenuItem';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import Stack from '@mui/material/Stack';
import TextField from '@mui/material/TextField';
import Typography from '@mui/material/Typography';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import {
  phoneAgeOptions,
  phoneBrandOptions,
  phoneCameraMpOptions,
  phoneConditionOptions,
  phoneDisplayHzOptions,
  phoneLimits,
  phoneModelsByBrand,
  phoneNetworkOptions,
  phoneRamOptions,
  phoneRepairHistoryOptions,
  phoneStorageOptions,
} from '../data/phoneOptions.js';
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

const SelectDropdown = ({
  label,
  value,
  options,
  error,
  onChange,
  disabled = false,
  helperText,
}) => (
  <TextField
    select
    fullWidth
    disabled={disabled}
    label={label}
    value={value}
    onChange={onChange}
    error={Boolean(error)}
    helperText={error || helperText}
  >
    {options.map((option) => {
      const optValue = typeof option === 'object' ? option.value : option;
      const optLabel = typeof option === 'object' ? option.label : option;
      return (
        <MenuItem key={optValue} value={optValue}>
          {optLabel}
        </MenuItem>
      );
    })}
  </TextField>
);

const YesNoRadioCard = ({ label, value, onChange }) => (
  <Box
    sx={{
      px: 2,
      py: 1,
      borderRadius: 2,
      border: `1px solid ${tokens.line}`,
      bgcolor: tokens.paperRaised,
    }}
  >
    <FormControl component="fieldset" fullWidth>
      <FormLabel sx={{ fontSize: '0.82rem', fontWeight: 600, color: 'text.primary' }}>
        {label}
      </FormLabel>
      <RadioGroup row value={value} onChange={onChange}>
        <FormControlLabel value="Yes" control={<Radio size="small" />} label="Yes" />
        <FormControlLabel value="No" control={<Radio size="small" />} label="No" />
      </RadioGroup>
    </FormControl>
  </Box>
);

const SAMPLE_IMEIS = [
  { label: 'Samsung Galaxy S23', imei: '355748110000002' },
  { label: 'Apple iPhone 15', imei: '354498550000002' },
  { label: 'OnePlus 12', imei: '861234050000002' },
];

const PhonePredictionFields = ({
  values,
  errors,
  handleChange,
  imei,
  onImeiChange,
  onImeiLookup,
  imeiLoading,
  imeiStatus,
}) => {
  const modelOptions = phoneModelsByBrand[values.brand] || [];

  return (
    <Box>
      <Box
        sx={{
          p: 2.25,
          mb: 3.5,
          borderRadius: 2.5,
          border: `1px solid ${tokens.line}`,
          bgcolor: 'rgba(20,184,174,0.04)',
        }}
      >
        <SectionLabel title="Quick Auto-Fill via IMEI (Optional)" />
        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} alignItems="flex-start">
          <TextField
            fullWidth
            size="small"
            label="15-digit IMEI Number"
            placeholder="Dial *#06# to find your phone IMEI"
            value={imei}
            onChange={(event) => onImeiChange(event.target.value)}
            inputProps={{ maxLength: 15, inputMode: 'numeric' }}
          />
          <Button
            type="button"
            variant="outlined"
            onClick={() => onImeiLookup()}
            disabled={imeiLoading}
            startIcon={imeiLoading ? <CircularProgress size={16} /> : <SearchRoundedIcon />}
            sx={{ whiteSpace: 'nowrap', minHeight: 40, px: 2.5 }}
          >
            {imeiLoading ? 'Looking up…' : 'Lookup Specs'}
          </Button>
        </Stack>
        <Stack direction="row" flexWrap="wrap" alignItems="center" useFlexGap spacing={0.75} sx={{ mt: 1.5 }}>
          <Typography variant="caption" color="text.secondary">
            Sample IMEIs:
          </Typography>
          {SAMPLE_IMEIS.map((item) => (
            <Chip
              key={item.imei}
              label={item.label}
              size="small"
              variant="outlined"
              onClick={() => {
                onImeiChange(item.imei);
                onImeiLookup(item.imei);
              }}
              sx={{ cursor: 'pointer' }}
            />
          ))}
        </Stack>
        {imeiStatus && (
          <Alert severity={imeiStatus.severity} sx={{ mt: 1.5 }}>
            {imeiStatus.message}
          </Alert>
        )}
      </Box>

      <SectionLabel title="Phone Specifications" />
      <Grid container spacing={2.5}>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Brand"
            value={values.brand}
            options={phoneBrandOptions}
            error={errors.brand}
            onChange={handleChange('brand')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Model"
            value={values.model}
            options={modelOptions}
            error={errors.model}
            onChange={handleChange('model')}
            disabled={!values.brand}
            helperText={!values.brand ? 'Select a brand first' : undefined}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="RAM"
            value={values.ram}
            options={phoneRamOptions}
            error={errors.ram}
            onChange={handleChange('ram')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Internal Storage"
            value={values.storage}
            options={phoneStorageOptions}
            error={errors.storage}
            onChange={handleChange('storage')}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <SelectDropdown
            label="Network"
            value={values.network}
            options={phoneNetworkOptions}
            error={errors.network}
            onChange={handleChange('network')}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <SelectDropdown
            label="Display Refresh Rate"
            value={values.displayHz}
            options={phoneDisplayHzOptions}
            error={errors.displayHz}
            onChange={handleChange('displayHz')}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <SelectDropdown
            label="Main Camera"
            value={values.cameraMp}
            options={phoneCameraMpOptions}
            error={errors.cameraMp}
            onChange={handleChange('cameraMp')}
          />
        </Grid>
      </Grid>

      <Divider sx={{ my: 3.5 }} />

      <SectionLabel title="Condition, Battery & Accessories" />
      <Grid container spacing={2.5}>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Overall Condition"
            value={values.condition}
            options={phoneConditionOptions}
            error={errors.condition}
            onChange={handleChange('condition')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Phone Age"
            value={values.ageYears}
            options={phoneAgeOptions}
            error={errors.ageYears}
            onChange={handleChange('ageYears')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            type="text"
            label="Battery Health (%)"
            value={values.batteryHealth}
            onChange={handleChange('batteryHealth')}
            error={Boolean(errors.batteryHealth)}
            helperText={
              errors.batteryHealth ||
              `${phoneLimits.batteryHealth.min}–${phoneLimits.batteryHealth.max}%`
            }
            inputProps={{ inputMode: 'numeric', pattern: '[0-9]*' }}
            InputProps={{
              endAdornment: <InputAdornment position="end">%</InputAdornment>,
            }}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <SelectDropdown
            label="Repair History"
            value={values.repairHistory}
            options={phoneRepairHistoryOptions}
            error={errors.repairHistory}
            onChange={handleChange('repairHistory')}
          />
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            type="text"
            label="Launch Price (Optional)"
            value={values.launchPriceInr}
            onChange={handleChange('launchPriceInr')}
            error={Boolean(errors.launchPriceInr)}
            helperText={
              errors.launchPriceInr ||
              'Optional (INR) — if omitted, launch price is estimated from the phone model'
            }
            inputProps={{ inputMode: 'numeric', pattern: '[0-9]*' }}
            InputProps={{
              endAdornment: <InputAdornment position="end">INR</InputAdornment>,
            }}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <YesNoRadioCard
            label="Screen Crack"
            value={values.screenCrack}
            onChange={handleChange('screenCrack')}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <YesNoRadioCard
            label="Original Box"
            value={values.box}
            onChange={handleChange('box')}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <YesNoRadioCard
            label="Original Charger"
            value={values.charger}
            onChange={handleChange('charger')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <YesNoRadioCard
            label="Original Invoice / Bill"
            value={values.invoice}
            onChange={handleChange('invoice')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <YesNoRadioCard
            label="Active Warranty"
            value={values.warranty}
            onChange={handleChange('warranty')}
          />
        </Grid>
      </Grid>
    </Box>
  );
};

export default PhonePredictionFields;
