import InputAdornment from '@mui/material/InputAdornment';
import TextField from '@mui/material/TextField';
import { laptopLimits } from '../data/laptopOptions.js';

const LaptopNumberField = ({
  field,
  label,
  values,
  errors,
  handleChange,
  hint,
  disabled = false,
  placeholder,
}) => {
  const { min, max, unit } = laptopLimits[field];

  return (
    <TextField
      fullWidth
      disabled={disabled}
      type="text"
      label={label}
      placeholder={placeholder}
      value={disabled && placeholder ? '' : values[field]}
      onChange={handleChange(field)}
      error={Boolean(errors[field])}
      helperText={errors[field] || hint || `${min}–${max} ${unit}`}
      inputProps={{
        inputMode: 'numeric',
        pattern: '[0-9]*',
      }}
      InputProps={{
        endAdornment: (
          <InputAdornment position="end">{unit}</InputAdornment>
        ),
      }}
    />
  );
};

export default LaptopNumberField;
