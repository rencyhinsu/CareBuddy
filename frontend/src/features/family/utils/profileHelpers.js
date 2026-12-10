export const GENDER_OPTIONS = ['Male', 'Female', 'Other'];

export const BLOOD_GROUP_OPTIONS = [
  'A+',
  'A-',
  'B+',
  'B-',
  'AB+',
  'AB-',
  'O+',
  'O-',
  'Unknown',
];

export const RELATIONSHIP_OPTIONS = [
  'Self',
  'Spouse',
  'Child',
  'Parent',
  'Sibling',
  'Grandparent',
  'Other',
];

export function getTodayIsoDate() {
  return new Date().toISOString().split('T')[0];
}

export function calculateAgeLabel(dobString) {
  if (!dobString) return '';
  const dob = new Date(`${dobString}T00:00:00`);
  if (Number.isNaN(dob.getTime())) return '';

  const today = new Date();
  if (dob > today) return 'Invalid date';

  let years = today.getFullYear() - dob.getFullYear();
  const monthDiff = today.getMonth() - dob.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
    years -= 1;
  }

  if (years >= 1) {
    return `${years} ${years === 1 ? 'year' : 'years'}`;
  }

  let months =
    (today.getFullYear() - dob.getFullYear()) * 12 + (today.getMonth() - dob.getMonth());
  if (today.getDate() < dob.getDate()) {
    months -= 1;
  }
  months = Math.max(months, 0);
  if (months >= 1) {
    return `${months} ${months === 1 ? 'month' : 'months'}`;
  }
  return 'Newborn (< 1 month)';
}

export function compressProfileImage(file) {
  return new Promise((resolve, reject) => {
    if (!file || !file.type.startsWith('image/')) {
      reject(new Error('Please select a valid image file (PNG, JPG, or WebP).'));
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      reject(new Error('Image size must be under 5 MB.'));
      return;
    }

    const reader = new window.FileReader();
    reader.onerror = () => reject(new Error('Unable to read the selected image.'));
    reader.onload = () => {
      const img = new window.Image();
      img.onerror = () => reject(new Error('Invalid image format.'));
      img.onload = () => {
        const maxSide = 256;
        const scale = Math.min(maxSide / img.width, maxSide / img.height, 1);
        const width = Math.max(Math.round(img.width * scale), 1);
        const height = Math.max(Math.round(img.height * scale), 1);

        const canvas = document.createElement('canvas');
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        if (!ctx) {
          reject(new Error('Unable to process image in browser.'));
          return;
        }
        ctx.drawImage(img, 0, 0, width, height);
        resolve(canvas.toDataURL('image/jpeg', 0.82));
      };
      img.src = String(reader.result);
    };
    reader.readAsDataURL(file);
  });
}
