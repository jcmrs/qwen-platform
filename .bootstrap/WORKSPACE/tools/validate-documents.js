#!/usr/bin/env node

/**
 * validate-documents.js
 * 
 * Tool for validating documents against the Document_Validation_Protocol.
 * This tool checks all markdown documents in a product for compliance.
 */

const fs = require('fs');
const path = require('path');

// Configuration
const WORKSPACE_ROOT = path.join(__dirname, '..');
const PRODUCTS_PATH = path.join(WORKSPACE_ROOT, '../PRODUCTS');

// Main function
function main() {
  console.log('=== Document Validation Tool ===');
  
  // Get product name from command line arguments
  const productName = process.argv[2];
  if (!productName) {
    console.log('Usage: node validate-documents.js <product-name>');
    console.log('This will validate all documents in the specified product against Document_Validation_Protocol.');
    process.exit(1);
  }

  const productPath = path.join(PRODUCTS_PATH, productName);
  
  if (!fs.existsSync(productPath)) {
    console.error(`Product directory does not exist: ${productPath}`);
    process.exit(1);
  }

  console.log(`Validating documents in product: ${productName}`);
  console.log(`Path: ${productPath}\n`);

  // Find all markdown files in the product
  const markdownFiles = findMarkdownFiles(productPath);
  
  if (markdownFiles.length === 0) {
    console.log('No markdown documents found in the product.');
    return;
  }

  console.log(`Found ${markdownFiles.length} markdown document(s) to validate:\n`);

  let totalValid = 0;
  for (const file of markdownFiles) {
    console.log(`Validating: ${path.relative(productPath, file)}`);
    const isValid = validateDocument(file);
    if (isValid) {
      totalValid++;
      console.log('  ✅ Valid\n');
    } else {
      console.log('  ❌ Invalid\n');
    }
  }

  console.log(`\n=== Validation Summary ===`);
  console.log(`Total documents: ${markdownFiles.length}`);
  console.log(`Valid documents: ${totalValid}`);
  console.log(`Invalid documents: ${markdownFiles.length - totalValid}`);
  console.log(`Success rate: ${Math.round((totalValid / markdownFiles.length) * 100)}%`);

  process.exit(markdownFiles.length === totalValid ? 0 : 1);
}

// Find all markdown files in a directory recursively
function findMarkdownFiles(dirPath) {
  const files = [];
  const items = fs.readdirSync(dirPath);

  for (const item of items) {
    const itemPath = path.join(dirPath, item);
    const stat = fs.statSync(itemPath);

    if (stat.isDirectory()) {
      files.push(...findMarkdownFiles(itemPath));
    } else if (item.endsWith('.md')) {
      files.push(itemPath);
    }
  }

  return files;
}

// Validate a single document against Document_Validation_Protocol
function validateDocument(filePath) {
  const content = fs.readFileSync(filePath, 'utf8');
  
  // Check for YAML frontmatter
  if (!content.startsWith('---')) {
    console.log('    ❌ Missing YAML frontmatter');
    return false;
  }
  
  // Find the end of YAML frontmatter
  const frontmatterEndIndex = content.indexOf('---', 3);
  if (frontmatterEndIndex === -1) {
    console.log('    ❌ Invalid YAML frontmatter format');
    return false;
  }
  
  const frontmatter = content.substring(3, frontmatterEndIndex);
  
  // Check required fields in frontmatter
  const requiredFields = ['title', 'version', 'date', 'status', 'author', 'category'];
  let missingFields = [];
  
  for (const field of requiredFields) {
    if (!frontmatter.includes(field + ':')) {
      missingFields.push(field);
    }
  }
  
  if (missingFields.length > 0) {
    console.log(`    ❌ Missing required frontmatter fields: ${missingFields.join(', ')}`);
  }
  
  // Check if date is in proper format (YYYY-MM-DD)
  const dateMatch = frontmatter.match(/date:\s*(.+)/);
  if (dateMatch) {
    const dateValue = dateMatch[1].trim();
    const dateRegex = /^\d{4}-\d{2}-\d{2}$/;
    if (!dateRegex.test(dateValue)) {
      console.log(`    ❌ Date format invalid: ${dateValue} (should be YYYY-MM-DD)`);
    }
  } else {
    console.log('    ❌ Date field not found in frontmatter');
  }
  
  // Check version format
  const versionMatch = frontmatter.match(/version:\s*(.+)/);
  if (versionMatch) {
    const versionValue = versionMatch[1].trim();
    const versionRegex = /^\d+\.\d+\.\d+$/;
    if (!versionRegex.test(versionValue)) {
      console.log(`    ❌ Version format invalid: ${versionValue} (should be X.Y.Z)`);
    }
  } else {
    console.log('    ❌ Version field not found in frontmatter');
  }
  
  // Check for proper heading structure
  const lines = content.split('\n');
  let hasH1 = false;
  for (const line of lines) {
    if (line.trim().startsWith('# ')) {
      hasH1 = true;
      break;
    }
  }
  
  if (!hasH1) {
    console.log('    ❌ No H1 heading found in document');
  }
  
  // If we have missing fields, return false
  if (missingFields.length > 0) {
    return false;
  }
  
  // Additional checks could be added here based on the Document_Validation_Protocol
  
  return true;
}

// Run main function
main();