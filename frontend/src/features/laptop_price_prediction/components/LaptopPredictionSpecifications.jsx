import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { isAppleSiliconCpu } from '../data/laptopOptions.js';
import { tokens } from '../../../theme.js';

const LaptopPredictionSpecifications = ({ values }) => {
  if (!values) {
    return null;
  }

  const storageLabel =
    values.storageType === 'SSD+HDD'
      ? `${values.ssdGb} GB ${values.ssdGen} + ${values.hddGb} GB HDD`
      : values.storageType === 'SSD'
        ? `${values.ssdGb} GB ${values.ssdGen}`
        : `${values.hddGb} GB HDD`;

  const cpuLabel = isAppleSiliconCpu(values.cpuFamily)
    ? values.cpuFamily
    : `${values.cpuFamily} (Gen ${values.cpuGeneration})`;

  const specifications = [
    `${values.brand} ${values.model}`,
    values.laptopType,
    cpuLabel,
    `${values.ram} GB RAM`,
    storageLabel,
    values.gpuRaw,
    `${values.screenSize}" · ${values.os}`,
    `${values.ageYears} yrs old`,
    `${values.condition} condition`,
    `${values.batteryHealth}% battery`,
    Number(values.warrantyMonths) > 0
      ? `${values.warrantyMonths} mo warranty`
      : 'No warranty',
    values.hasCharger ? 'Charger included' : 'No charger',
    values.hasBill ? 'With bill' : 'No bill',
  ];

  if (values.priceNewInr !== '' && values.priceNewInr !== null && values.priceNewInr !== undefined) {
    specifications.push(
      `New price: ₹${Number(values.priceNewInr).toLocaleString('en-IN')}`
    );
  }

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

export default LaptopPredictionSpecifications;
