#!/usr/bin/env node

/**
 * list-products.js
 * 
 * Tool for listing all products in the workspace registry.
 * This tool provides information about registered products and their status.
 */

const fs = require('fs');
const path = require('path');

// Configuration
const WORKSPACE_ROOT = path.join(__dirname, '..');
const REGISTRY_PATH = path.join(WORKSPACE_ROOT, 'registry.json');

// Read registry
let registry;
try {
  registry = JSON.parse(fs.readFileSync(REGISTRY_PATH, 'utf8'));
} catch (error) {
  console.error('Error reading registry.json:', error.message);
  process.exit(1);
}

// Main function
function main() {
  console.log('=== Product Listing Tool ===\n');
  
  if (registry.products.length === 0) {
    console.log('No products registered in the workspace.');
    return;
  }
  
  console.log(`Found ${registry.products.length} registered product(s):\n`);
  
  // Sort products by name
  const sortedProducts = [...registry.products].sort((a, b) => a.name.localeCompare(b.name));
  
  for (const product of sortedProducts) {
    console.log(`Name: ${product.name}`);
    console.log(`  ID: ${product.id}`);
    console.log(`  Methodology: ${product.methodology}`);
    console.log(`  Status: ${product.status}`);
    console.log(`  Created: ${product.created}`);
    console.log(`  Last Updated: ${product.last_updated}`);
    console.log(`  Description: ${product.description}`);
    console.log(`  Path: ${product.path}`);
    
    if (product.dependencies && product.dependencies.length > 0) {
      console.log(`  Dependencies: ${product.dependencies.join(', ')}`);
    }
    
    if (product.tags && product.tags.length > 0) {
      console.log(`  Tags: ${product.tags.join(', ')}`);
    }
    
    console.log(''); // Empty line for readability
  }
  
  // Summary by methodology
  console.log('=== Summary by Methodology ===');
  const methodologyCounts = {};
  for (const product of registry.products) {
    methodologyCounts[product.methodology] = (methodologyCounts[product.methodology] || 0) + 1;
  }
  
  for (const [methodology, count] of Object.entries(methodologyCounts)) {
    console.log(`${methodology}: ${count} product(s)`);
  }
  
  // Summary by status
  console.log('\n=== Summary by Status ===');
  const statusCounts = {};
  for (const product of registry.products) {
    statusCounts[product.status] = (statusCounts[product.status] || 0) + 1;
  }
  
  for (const [status, count] of Object.entries(statusCounts)) {
    console.log(`${status}: ${count} product(s)`);
  }
}

// Run main function
main();