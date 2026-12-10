import {
  Activity,
  Bot,
  Brain,
  Droplets,
  Dumbbell,
  HeartHandshake,
  Hospital,
  Pill,
  Stethoscope,
  Syringe,
  Users,
  Utensils,
} from 'lucide-react';

export const FAMILY_FEATURES = [
  {
    to: '/ai-chatbot',
    label: 'AI Chatbot',
    icon: Bot,
    modeLabel: 'Family Mode',
    description:
      'Your intelligent CareBuddy assistant for quick family health guidance and Q&A.',
  },
  {
    to: '/family-profile',
    label: 'Family Profile',
    icon: Users,
    modeLabel: 'Family Mode',
    description:
      'Manage profiles, medical summaries, and emergency contacts for your entire family.',
  },
  {
    to: '/medications',
    label: 'Medication Management',
    icon: Pill,
    modeLabel: 'Family Mode',
    description:
      'Organize daily prescriptions, dosage schedules, and adherence tracking for loved ones.',
  },
  {
    to: '/vaccination',
    label: 'Vaccination',
    icon: Syringe,
    modeLabel: 'Family Mode',
    description:
      'Keep immunization records and upcoming vaccine reminders up to date for every member.',
  },
  {
    to: '/nearby-hospitals',
    label: 'Nearby Hospitals & Services',
    icon: Hospital,
    modeLabel: 'Family Mode',
    description:
      'Locate nearby hospitals, clinics, pharmacies, and emergency care services quickly.',
  },
  {
    to: '/caretaker-connection',
    label: 'Caretaker / Nurse Connection',
    icon: Stethoscope,
    modeLabel: 'Family Mode',
    description:
      'Connect and coordinate with verified nurses and home caretakers for family support.',
  },
  {
    to: '/dietary-plan',
    label: 'Personal Dietary Plan',
    icon: Utensils,
    modeLabel: 'Family Mode',
    description:
      'Structured nutrition and meal plans tailored to individual health goals and needs.',
  },
];

export const PERSONAL_FEATURES = [
  {
    to: '/hydration',
    label: 'Hydration Tracking',
    icon: Droplets,
    modeLabel: 'Personal Mode',
    description:
      'Log daily water intake, set gentle reminders, and reach your hydration targets.',
  },
  {
    to: '/fitness',
    label: 'Fitness Tracking',
    icon: Dumbbell,
    modeLabel: 'Personal Mode',
    description:
      'Track workouts, daily steps, active minutes, and personal fitness milestones.',
  },
  {
    to: '/mental-health',
    label: 'Mental Health & Mood Tracking',
    icon: Brain,
    modeLabel: 'Personal Mode',
    description:
      'Check in on daily mood, stress levels, sleep quality, and mindfulness habits.',
  },
  {
    to: '/physical-health',
    label: 'Physical Health Tracking',
    icon: Activity,
    modeLabel: 'Personal Mode',
    description:
      'Monitor vitals, energy, symptoms, and physical wellness trends over time.',
  },
  {
    to: '/women-health',
    label: 'Women Health',
    icon: HeartHandshake,
    modeLabel: 'Personal Mode',
    description:
      'Cycle tracking, wellness logs, and personalized women’s health insights.',
  },
];

export const ALL_MODE_FEATURES = [...FAMILY_FEATURES, ...PERSONAL_FEATURES];
