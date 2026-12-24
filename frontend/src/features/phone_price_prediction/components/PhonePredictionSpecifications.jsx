import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { tokens } from '../../../theme.js';

const PhonePredictionSpecifications = ({ values }) => {
  if (!values) {
    return null;
  }

  const specifications = [
    `${values.brand} ${values.model}`,
    `${values.ram} GB RAM`,
    `${values.storage} GB storage`,
    values.network,
    `${values.displayHz} Hz`,
    `${values.cameraMp} MP`,
    `${values.ageYears} yrs old`,
    `${values.condition} condition`,
    `${values.batteryHealth}% battery`,
    values.screenCrack === 'Yes' ? 'Screen cracked' : 'No screen crack',
    values.repairHistory === 'None' ? 'Never repaired' : values.repairHistory,
    values.box === 'Yes' ? 'Box included' : 'No box',
    values.charger === 'Yes' ? 'Charger included' : 'No charger',
    values.invoice === 'Yes' ? 'Invoice included' : 'No invoice',
    values.warranty === 'Yes' ? 'Under warranty' : 'No warranty',
  ];

  return (
    <Stack spacing={1} sx={{ mt: 3, pt: 3, borderTop: `1px solid ${tokens.line}` }}>
      <Typography variant="caption" color="text.secondary">
        Prediction generated for
      </Typography>
      <Stack direction="row" flexWrap="wrap" useFlexGap spacing={0.75}>
        {specifications.map((specification, index) => (
          <Chip
            key={`${index}-${specification}`}
            label={specification}
            size="small"
            variant="outlined"
          />
        ))}
      </Stack>
    </Stack>
  );
};

export default PhonePredictionSpecifications;
