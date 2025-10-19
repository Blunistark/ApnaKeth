# Route Navigation Fix - `/land-details` → `/analysis`

## Issue
After data ingestion is triggered, the app shows a warning:
```
No routes matched location "/land-details/691bf455-8aae-4126-8ef0-2ba3df756b00"
```

## Root Cause
The frontend was trying to navigate to `/land-details/:land_id` but this route was never added to the router configuration in `App.tsx`. The `/land-details` route was:
1. Not defined in the routes
2. Just a reference to a future page that was never implemented
3. Causing navigation failures

## Solution
Updated navigation to use the existing `/analysis` route which shows the AI analysis dashboard with all ML model results:

### Files Modified

#### 1. **LandsScreen.tsx** - View Details Button
**Before:**
```tsx
const handleViewDetails = () => {
  if (selectedLandId) {
    navigate(`/land-details/${selectedLandId}`);
  }
};
```

**After:**
```tsx
const handleViewDetails = () => {
  if (selectedLandId) {
    navigate('/analysis');
  }
};
```

The `/analysis` route already manages `selectedLandId` through Zustand store, so the land selection is preserved.

#### 2. **ArivStyleChat.tsx** - AI Chat Route Aliases
**Before:**
```typescript
const ROUTE_ALIASES: Record<string, string> = {
  'land details': '/land-details',
  'crop details': '/land-details',
  'फसल': '/land-details',
  // ...
};

const FORM_DESCRIPTIONS: Record<string, string> = {
  '/land-details': 'Enter detailed information about crops, irrigation, and fertilizers',
  // ...
};
```

**After:**
```typescript
const ROUTE_ALIASES: Record<string, string> = {
  'land details': '/analysis',
  'crop details': '/analysis',
  'फसल': '/analysis',
  // ...
};

const FORM_DESCRIPTIONS: Record<string, string> = {
  '/analysis': 'AI-powered crop analysis dashboard - view ML models results',
  // ...
};
```

When users ask the AI chat about "land details" or "crop details", it now routes to `/analysis` which displays comprehensive ML analysis.

## User Experience Flow
1. ✅ User creates land parcel in onboarding
2. ✅ Data ingestion triggers automatically
3. ✅ User clicks "View Details" on lands screen → routes to `/analysis`
4. ✅ AnalysisPage displays ML results for selected land
5. ✅ User can ask AI chat about "crop details" → routes to `/analysis`

## Routes Currently Available
- `/` - Login (default)
- `/login` - Login page
- `/register` - Registration page
- `/onboarding` - Land creation with map
- `/lands` - Land list view
- `/analysis` - AI analysis dashboard (5 ML models)
- `/equipment` - Equipment page
- `/settings` - Settings

## Future Enhancement
If a dedicated `/land-details` page is implemented in the future:
1. Create `LandDetailsScreen.tsx` component
2. Add route to `App.tsx`: `<Route path="/land-details/:land_id" element={<LandDetailsScreen />} />`
3. Update navigation back to `navigate(`/land-details/${selectedLandId}`)`
4. Update chat aliases back to `/land-details`

## Status
✅ Fixed - Navigation now works properly without route warnings
