#!/usr/bin/env node

/**
 * validate-product.js
 * 
 * Tool for validating products against methodology frameworks and document protocols.
 * This tool ensures products follow complete methodology implementation.
 */

const fs = require('fs');
const path = require('path');

// Configuration
const WORKSPACE_ROOT = path.join(__dirname, '..');
const CONFIG_PATH = path.join(WORKSPACE_ROOT, 'config.json');
const REGISTRY_PATH = path.join(WORKSPACE_ROOT, 'registry.json');
const PRODUCTS_PATH = path.join(WORKSPACE_ROOT, '../PRODUCTS');

// Read configuration
let config;
try {
  config = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
} catch (error) {
  console.error('Error reading config.json:', error.message);
  process.exit(1);
}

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
  console.log('=== Product Validation Tool ===');
  
  // Get product name from command line arguments
  const productName = process.argv[2];
  if (!productName) {
    console.log('Usage: node validate-product.js <product-name>');
    console.log('Available products:');
    registry.products.forEach(product => {
      console.log(`  - ${product.name} (${product.methodology})`);
    });
    process.exit(1);
  }

  // Find product in registry
  const product = registry.products.find(p => p.name === productName);
  if (!product) {
    console.error(`Product '${productName}' not found in registry.`);
    process.exit(1);
  }

  const productPath = path.join(WORKSPACE_ROOT, product.path);
  
  console.log(`Validating product: ${productName}`);
  console.log(`Methodology: ${product.methodology}`);
  console.log(`Path: ${productPath}\n`);

  // Validate product structure
  const structureValid = validateProductStructure(productPath);
  
  // Validate methodology compliance
  const methodologyValid = validateMethodologyCompliance(productPath, product.methodology);
  
  // Validate documents
  const documentsValid = validateDocuments(productPath);

  // Summary
  console.log('\n=== Validation Summary ===');
  console.log(`Product Structure: ${structureValid ? 'PASS' : 'FAIL'}`);
  console.log(`Methodology Compliance: ${methodologyValid ? 'PASS' : 'FAIL'}`);
  console.log(`Document Validation: ${documentsValid ? 'PASS' : 'FAIL'}`);
  
  const overallValid = structureValid && methodologyValid && documentsValid;
  console.log(`Overall Status: ${overallValid ? 'PASS' : 'FAIL'}`);

  process.exit(overallValid ? 0 : 1);
}

// Validate product directory structure
function validateProductStructure(productPath) {
  console.log('Validating product structure...');
  
  const requiredDirs = ['src', 'docs', 'tests', '.methodology'];
  let allDirsExist = true;
  
  for (const dir of requiredDirs) {
    const dirPath = path.join(productPath, dir);
    if (!fs.existsSync(dirPath)) {
      console.log(`  ❌ Missing directory: ${dir}`);
      allDirsExist = false;
    } else {
      console.log(`  ✅ Directory exists: ${dir}`);
    }
  }
  
  // Check for PRODUCT.md
  const productMdPath = path.join(productPath, 'PRODUCT.md');
  if (!fs.existsSync(productMdPath)) {
    console.log('  ❌ Missing file: PRODUCT.md');
    allDirsExist = false;
  } else {
    console.log('  ✅ File exists: PRODUCT.md');
  }
  
  return allDirsExist;
}

// Validate methodology compliance
function validateMethodologyCompliance(productPath, methodology) {
  console.log(`Validating ${methodology} compliance...`);
  
  const productMdPath = path.join(productPath, 'PRODUCT.md');
  if (!fs.existsSync(productMdPath)) {
    console.log('  ❌ PRODUCT.md not found');
    return false;
  }
  
  const content = fs.readFileSync(productMdPath, 'utf8');
  
  // Check if methodology is specified in the document
  if (!content.includes(methodology)) {
    console.log(`  ❌ Methodology ${methodology} not found in PRODUCT.md`);
    return false;
  }
  
  // Check for implementation completeness indicators
  const completenessIndicators = [
    'implementation',
    'complete',
    'fully implemented',
    'comprehensive'
  ];
  
  let hasCompletenessIndicators = false;
  for (const indicator of completenessIndicators) {
    if (content.toLowerCase().includes(indicator)) {
      hasCompletenessIndicators = true;
      break;
    }
  }
  
  if (!hasCompletenessIndicators) {
    console.log('  ⚠️  No clear implementation completeness indicators found in PRODUCT.md');
  } else {
    console.log('  ✅ Implementation completeness indicators found');
  }
  
  console.log(`  ✅ ${methodology} compliance check passed`);
  return true;
}

// Validate documents against Document_Validation_Protocol
function validateDocuments(productPath) {
  console.log('Validating documents against Document_Validation_Protocol...');
  
  // Check PRODUCT.md specifically
  const productMdPath = path.join(productPath, 'PRODUCT.md');
  if (!fs.existsSync(productMdPath)) {
    console.log('  ❌ PRODUCT.md not found for document validation');
    return false;
  }
  
  const content = fs.readFileSync(productMdPath, 'utf8');
  
  // Check for YAML frontmatter
  if (!content.startsWith('---')) {
    console.log('  ❌ Missing YAML frontmatter in PRODUCT.md');
    return false;
  }
  
  // Find the end of YAML frontmatter
  const frontmatterEnd = content.indexOf('---', 3);
  if (frontmatterEnd === -1) {
    console.log('  ❌ Invalid YAML frontmatter in PRODUCT.md');
    return false;
  }
  
  const frontmatter = content.substring(3, frontmatterEnd);
  
  // Check required fields in frontmatter
  const requiredFields = ['title', 'version', 'date', 'status', 'author', 'category'];
  let hasAllFields = true;
  
  for (const field of requiredFields) {
    if (!frontmatter.includes(field + ':')) {
      console.log(`  ❌ Missing required field in frontmatter: ${field}`);
      hasAllFields = false;
    }
  }
  
  if (hasAllFields) {
    console.log('  ✅ Document has proper YAML frontmatter with required fields');
  }
  
  // Check for document structure elements
  const structureElements = ['#', '##', '###', '- [ ]', '1.', '2.'];
  let hasStructure = false;
  
  for (const element of structureElements) {
    if (content.includes(element)) {
      hasStructure = true;
      break;
    }
  }
  
  if (!hasStructure) {
    console.log('  ❌ Document appears to lack proper structure');
    return false;
  }
  
  console.log('  ✅ Document structure validation passed');
  return hasAllFields;
}

// Run main function
main();