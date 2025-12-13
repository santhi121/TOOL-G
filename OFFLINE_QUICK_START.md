# Offline Mode - Quick Start Guide

## What Changed?

Your Site Monitoring Dashboard now includes **automatic offline support** with intelligent fallback. The system detects when you go offline and seamlessly switches to using cached data.

## Visual Indicators

### Status Bar
When you lose internet connection, a yellow/orange bar appears at the top:
```
📡 Offline Mode - Using cached data. Map tiles unavailable.
```

When you reconnect, a green bar briefly shows:
```
✅ Connection restored - Online mode
```

## Key Features

### Online Mode (Default)
- ✅ Full interactive map with OpenStreetMap tiles
- ✅ Real-time site pinging
- ✅ Add/edit/delete sites
- ✅ Automatic refresh with set intervals

### Offline Mode (Automatic)
- ✅ View all cached sites and status
- ✅ See sites on map with India state boundaries
- ✅ Manual poll button (queued for when online)
- ✅ Refresh rate selector
- ✅ Full dashboard interface
- ⚠️ Map tiles show as grey (use browser cache if available)
- ⚠️ Real-time pinging disabled (no backend access)
- ⚠️ Cannot add new sites without backend

## How It Works

### Automatic Data Caching
1. Every time you load sites successfully, they're saved locally
2. **LocalStorage** used (like browser bookmarks, permanent until cleared)
3. No manual action needed

### Smart Fallback
1. Map tries to load tiles from OpenStreetMap
2. If offline → Shows grey placeholders + state boundaries
3. If online but server down → Same fallback
4. Markers always display correctly

### Real-Time Detection
- Browser automatically detects online/offline status
- Notifications appear instantly
- No page refresh needed

## Testing Offline Mode

### Method 1: Browser DevTools (Recommended)
1. Open DevTools (`F12` key)
2. Go to **Network** tab
3. Check the **Offline** checkbox
4. Reload page
5. Try navigating - everything works with cached data!

### Method 2: Disconnect Internet
1. Disconnect your WiFi or unplug ethernet
2. Refresh dashboard
3. Yellow offline bar appears
4. Cached data loads automatically

### Reconnecting
1. Check "Offline" checkbox again or reconnect internet
2. Green status bar appears briefly
3. Fresh data auto-refreshes
4. Normal operation resumes

## What's Cached?

### Saved Automatically
- ✅ All site names, IPs, locations
- ✅ Current status (Up/Down)
- ✅ Last ping timestamps
- ✅ Response times
- ✅ Device names

### Browser Cache (Automatic)
- ✅ Previously viewed map tiles
- ✅ CSS and JavaScript files
- ✅ GeoJSON boundary data

### NOT Cached
- ❌ New sites added offline (queued for sync)
- ❌ Backend API responses (except main site list)
- ❌ Real-time polling data

## Storage

### Size Used
- ~1-5KB per site on average
- Browser limit: 5-10MB per website
- Typical setup: <1MB total

### How to Clear
1. Open DevTools (`F12`)
2. Go to **Application** tab
3. Select **Local Storage**
4. Find your site (localhost:8000 or your domain)
5. Click "Clear All"

## Workflow Examples

### Example 1: Normal Day
```
9:00 AM  - Connect to WiFi, open dashboard
9:05 AM  - Sites load and cache automatically
9:30 AM  - Connection drops (building elevator)
9:31 AM  - Dashboard shows offline bar, cached sites still visible
9:35 AM  - WiFi reconnects
9:36 AM  - Green "online" notification, fresh data loads
```

### Example 2: Remote Work
```
Morning   - Work from office (online) - all features work
Afternoon - Move to coffee shop, WiFi weak
          - Dashboard automatically switches to offline mode
          - View cached sites even with spotty connection
Evening   - Return to office
          - Automatic refresh resumes when connection stable
```

### Example 3: First Offline Use
```
First visit - Dashboard loads normally (online)
Later       - Go offline
            - Cached site list available
            - Map shows boundaries
            - All previous data accessible
```

## Notifications You'll See

| Message | Meaning | Action |
|---------|---------|--------|
| 📡 Offline Mode - Using cached data | You're offline, using saved data | Normal - continue working |
| ✅ Connection restored - Online mode | Back online, data refreshing | Normal - everything syncs |
| No cached data available and offline | Offline with no previous data | Reconnect to start monitoring |
| Failed to load sites: [error] | Backend unreachable but online | Check server is running |

## Troubleshooting

### Issue: Status bar doesn't appear
**Solution**: Not offline - bar only shows when disconnected

### Issue: Sites not showing offline
**Solution**: Need to load them once online first (to cache)

### Issue: Map shows grey tiles
**Solution**: Expected offline behavior - boundaries still visible

### Issue: Can't add sites offline
**Solution**: Backend needed - add when online, or wait for connection

### Issue: Old cached data showing
**Solution**: Reload page (Ctrl+R) to force fresh fetch if online

## Browser Compatibility

### Works In
- ✅ Chrome/Edge (99+)
- ✅ Firefox (97+)
- ✅ Safari (16+)
- ✅ Mobile browsers (latest versions)

### Requirements
- LocalStorage enabled (usually default)
- JavaScript enabled (required for dashboard)
- Not in private/incognito mode

## Advanced: Manual Checks (DevTools)

### Check Cached Data
```javascript
// In DevTools Console
localStorage.getItem('cachedSites')
localStorage.getItem('sitesCacheTime')
```

### Check Connection
```javascript
navigator.onLine  // true (online) or false (offline)
```

### Force Clear Cache
```javascript
localStorage.clear()  // Removes all cached data
```

## Best Practices

### For Best Offline Experience
1. ✅ Load dashboard regularly when online (keeps cache fresh)
2. ✅ Add all sites when online (cached immediately)
3. ✅ Use manual poll to verify offline sites work
4. ✅ Check status bar indicator for mode confirmation

### To Maintain Performance
1. Don't add hundreds of sites (browser cache has limits)
2. Clear cache if using multiple monitoring dashboards
3. Allow auto-refresh (speeds up real-time monitoring)
4. Disable offline mode simulator (DevTools) when not testing

## Features Coming Soon

- 🔄 Service Workers (true background sync)
- 🗺️ Downloaded map tiles (full offline maps)
- 📊 More data caching options
- 🔔 Offline notifications

## Need Help?

### Common Questions

**Q: Does offline mode work on mobile?**
A: Yes! Same functionality on iOS Safari and Android Chrome.

**Q: Can I download the map for offline use?**
A: Current version shows boundaries only. Full tiles can be cached by browser or downloaded in future versions.

**Q: How long is data cached?**
A: Until you clear browser cache or manually clear via DevTools.

**Q: What if my internet is really slow?**
A: System tries to load fresh data, falls back to cache if timeout. You get fallback behavior with option to refresh.

**Q: Can I add sites while offline?**
A: No - backend database required. Changes will queue in future versions.

## Summary

Your monitoring dashboard is now **always available**, even without internet:

- 🟢 **Online**: Full features with live updates
- 🟠 **Offline**: Read-only access with all cached data
- 🔄 **Auto-switching**: Transparent to user
- 💾 **Always synced**: Fresh data loads automatically online

No extra configuration needed - it just works! 🚀
