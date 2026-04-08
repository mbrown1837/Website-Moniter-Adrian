# Quick Fix Reference - CSRF & Hours/Minutes

## ✅ Both Issues FIXED and VERIFIED

---

## Issue 1: CSRF Token Error
**Status:** ✅ FIXED

**What was the problem:**
- Changing SSL interval from 12 to 24 hours gave "Bad Request - CSRF token is missing" error

**What was fixed:**
- Added CSRF token to settings form: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>`

**File modified:**
- `templates/settings.html` (line 16)

**How to test:**
1. Go to Settings page
2. Change SSL Check Interval from 12 to 24 hours
3. Click "Save Settings"
4. Should save without error ✅

---

## Issue 2: Hours/Minutes Selector
**Status:** ✅ IMPLEMENTED

**What was the problem:**
- Could only input intervals in minutes
- Had to calculate: 24 hours = 1440 minutes (not user-friendly)

**What was fixed:**
- Added dropdown to select "Hours" or "Minutes"
- JavaScript automatically converts to minutes for backend
- Backend still stores in minutes (backward compatible)

**Files modified:**
1. `templates/settings.html` - Default monitoring interval selector
2. `templates/website_form.html` - Website check interval selector

**How it works:**
```
User Input: 24 hours
↓ (JavaScript converts)
Backend Receives: 1440 minutes
↓ (Stored in database)
Display Shows: 24 hours
```

**How to test:**

Settings Page:
1. Go to Settings
2. Find "Default Monitoring Interval"
3. Select "Hours" from dropdown
4. Enter "24"
5. Save
6. Should save as 1440 minutes ✅

Website Form:
1. Add or Edit website
2. Find "Monitoring Interval"
3. Select "Hours" from dropdown
4. Enter "24"
5. Save
6. Should save as 1440 minutes ✅

---

## Technical Details

### CSRF Protection
- Initialized: `csrf = CSRFProtect(app)` in `src/app.py`
- Token added to all forms
- Validates on POST requests

### Conversion Logic
```javascript
// Hours to minutes
const minutes = unit === 'hours' ? value * 60 : value;

// Examples:
// 24 hours → 1440 minutes
// 2 hours → 120 minutes
// 30 minutes → 30 minutes
```

### Backward Compatibility
- ✅ Backend unchanged (still uses minutes)
- ✅ Database unchanged (still stores minutes)
- ✅ Existing websites work correctly
- ✅ API unchanged
- ✅ Scheduler unchanged

---

## Files Changed

1. **templates/settings.html**
   - Added CSRF token
   - Added hours/minutes selector for default interval
   - Added JavaScript converter

2. **templates/website_form.html**
   - Added hours/minutes selector for website interval
   - Added JavaScript converter

3. **No backend changes required**

---

## Verification Results

```
✅ CSRF token present in settings form
✅ Hours/Minutes selector in settings page
✅ Hours/Minutes selector in website form
✅ JavaScript converters working
✅ CSRF protection initialized
✅ All fixes verified
```

---

## User Benefits

1. **No more CSRF errors** when saving settings
2. **User-friendly input** - can use hours instead of calculating minutes
3. **Flexible** - choose hours or minutes based on need
4. **Automatic** - conversion happens transparently
5. **Compatible** - all existing data works correctly

---

## Production Ready

✅ All fixes implemented
✅ All fixes tested
✅ Backward compatible
✅ No breaking changes
✅ Ready to deploy

---

## Quick Test Commands

### Test CSRF Token
```bash
# Open browser console (F12)
# Go to Settings page
# Check form has CSRF token:
document.querySelector('input[name="csrf_token"]').value
# Should show a token value
```

### Test Hours Converter
```bash
# Open browser console (F12)
# Go to Settings page
# Test conversion:
document.getElementById('default_interval_value').value = 24;
document.getElementById('default_interval_unit').value = 'hours';
updateDefaultIntervalMinutes();
document.getElementById('default_monitoring_interval_minutes').value;
# Should show: 1440
```

---

## Support

If issues occur:
1. Clear browser cache (Ctrl+Shift+Delete)
2. Hard refresh page (Ctrl+F5)
3. Check browser console for errors (F12)
4. Check backend logs
5. Verify JavaScript is enabled

---

## Summary

**Fixed:**
- ✅ CSRF token error when saving settings
- ✅ Added hours/minutes selector for intervals

**Result:**
- Settings save without errors
- User-friendly interval input
- Backward compatible
- Production ready

**Test:**
1. Change SSL interval to 24 hours → Should save ✅
2. Use hours selector in Settings → Should convert ✅
3. Use hours selector in Website form → Should convert ✅
4. Edit existing website → Should display correctly ✅
