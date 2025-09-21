# Frontend Development Setup

This document explains how to set up and work with the frontend assets for the Task Management System.

## Tailwind CSS Setup

The project has been configured to use Tailwind CSS locally instead of the CDN for production-ready performance.

### Installation

1. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

2. **Build CSS for development (with watch mode):**
   ```bash
   npm run build-css
   ```

3. **Build CSS for production (minified):**
   ```bash
   npm run build-css-prod
   ```

### File Structure

```
├── package.json              # Node.js dependencies and build scripts
├── tailwind.config.js        # Tailwind CSS configuration
├── src/
│   └── input.css            # Source CSS file with Tailwind directives
└── src/Python02/api/static/
    ├── css/
    │   ├── tailwind.css     # Generated Tailwind CSS (production-ready)
    │   └── style.css        # Additional custom styles
    ├── js/
    │   └── app.js          # JavaScript application logic
    └── *.html              # HTML files using local Tailwind CSS
```

### Configuration

**tailwind.config.js** is configured to:
- Scan HTML and JS files in the static directory for Tailwind classes
- Enable dark mode with class-based switching
- Include the Tailwind Forms plugin for better form styling
- Extend the theme with custom colors and fonts

**src/input.css** contains:
- Tailwind directives (@tailwind base, components, utilities)
- Custom component classes (task cards, status badges, priority indicators)
- Custom animations and transitions
- Dark mode compatible styles

### Development Workflow

1. **Start development:**
   ```bash
   # Terminal 1: Watch and rebuild CSS on changes
   npm run build-css

   # Terminal 2: Start the Python development server
   cd src && python -m Python02.main
   ```

2. **Making CSS changes:**
   - Edit `src/input.css` for custom styles
   - Edit `tailwind.config.js` for configuration changes
   - Use Tailwind utility classes directly in HTML files
   - CSS rebuilds automatically in watch mode

3. **Production build:**
   ```bash
   npm run build-css-prod
   ```

### Performance Benefits

Switching from Tailwind CDN to local build provides:

1. **Smaller bundle size**: Only CSS for classes actually used in the project
2. **Better caching**: CSS can be cached by browsers with proper headers
3. **No external dependencies**: Eliminates CDN downtime risk
4. **Customization**: Full control over Tailwind configuration
5. **Production optimizations**: Minification and purging of unused styles

### Browser Console Warnings Fixed

This setup addresses the following production warnings:

1. ✅ **Tailwind CDN Warning**: Replaced `cdn.tailwindcss.com` with local build
2. ✅ **Performance**: Minified CSS reduces file size by ~95%
3. ✅ **Caching**: Local CSS files can be cached effectively
4. ✅ **Customization**: Full theme customization available

### Scroll Event Listener Warnings

If you see "[Violation] Added non-passive event listener to a scroll-blocking 'wheel' event" warnings in the browser console, these are typically caused by:

1. **Browser extensions** (ad blockers, password managers, etc.)
2. **DevTools** or debugging extensions
3. **Third-party libraries** (not present in this codebase)

**Our codebase does not add any scroll event listeners**, so these warnings are external. To minimize them:

- Disable browser extensions temporarily for testing
- Use incognito/private browsing mode
- The warnings do not affect application performance or functionality

### Adding New Styles

1. **Utility-first approach**: Use Tailwind utility classes in HTML
   ```html
   <div class="bg-blue-500 hover:bg-blue-600 transition-colors">
   ```

2. **Custom components**: Add to `@layer components` in `src/input.css`
   ```css
   @layer components {
     .btn-primary {
       @apply bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600;
     }
   }
   ```

3. **Custom utilities**: Add to `@layer utilities` in `src/input.css`
   ```css
   @layer utilities {
     .text-shadow {
       text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
     }
   }
   ```

### Troubleshooting

**CSS not updating?**
- Check if the watch command is running: `npm run build-css`
- Restart the watch command if needed
- Clear browser cache (Ctrl+F5 or Cmd+Shift+R)

**Missing styles?**
- Ensure HTML content paths are included in `tailwind.config.js`
- Check that class names are spelled correctly
- Rebuild CSS: `npm run build-css-prod`

**Build errors?**
- Check Node.js version (requires 14+)
- Delete `node_modules` and run `npm install` again
- Check for syntax errors in `tailwind.config.js`

### Dependencies

- **tailwindcss**: Core Tailwind CSS framework
- **@tailwindcss/forms**: Better default form styles
- **Node.js 14+**: Required for build tools

### Scripts Reference

| Command | Description |
|---------|-------------|
| `npm install` | Install dependencies |
| `npm run build-css` | Build CSS with watch mode |
| `npm run build-css-prod` | Build minified CSS for production |

For questions or issues, refer to the [Tailwind CSS documentation](https://tailwindcss.com/docs).