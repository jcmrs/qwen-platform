#!/usr/bin/env node

/**
 * sync-upstream.js
 * 
 * Tool for managing access to UPSTREAM resources.
 * This tool provides information about available upstream resources but does not create links.
 * Products access UPSTREAM resources as needed without creating dependencies that break portability.
 */

const fs = require('fs');
const path = require('path');

// Configuration
const WORKSPACE_ROOT = path.join(__dirname, '..');
const CONFIG_PATH = path.join(WORKSPACE_ROOT, 'config.json');
const UPSTREAM_PATH = path.join(WORKSPACE_ROOT, '../UPSTREAM');

// Read configuration
let config;
try {
  config = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
} catch (error) {
  console.error('Error reading config.json:', error.message);
  process.exit(1);
}

// Main function
function main() {
  console.log('=== UPSTREAM Sync Tool ===');
  console.log('This tool provides information about available upstream resources.');
  console.log('Products access UPSTREAM resources as needed without creating dependencies.\n');
  
  if (!fs.existsSync(UPSTREAM_PATH)) {
    console.log(`UPSTREAM directory does not exist: ${UPSTREAM_PATH}`);
    console.log('Available resources must be cloned separately.');
    return;
  }

  console.log(`UPSTREAM directory found: ${UPSTREAM_PATH}`);
  
  // List contents of UPSTREAM directory
  const upstreamContents = fs.readdirSync(UPSTREAM_PATH);
  
  if (upstreamContents.length === 0) {
    console.log('UPSTREAM directory is empty.');
    return;
  }

  console.log(`\nAvailable upstream resources (${upstreamContents.length} items):`);
  for (const item of upstreamContents) {
    const itemPath = path.join(UPSTREAM_PATH, item);
    const stat = fs.statSync(itemPath);
    
    if (stat.isDirectory()) {
      console.log(`  [DIR]  ${item}/`);
    } else {
      console.log(`  [FILE] ${item}`);
    }
  }

  console.log('\nNote: Products access UPSTREAM resources as needed without creating');
  console.log('symlinks or hard dependencies that would break portability.');
  console.log('Products should copy resources they need rather than linking to them.');
}

// Run main function
main();