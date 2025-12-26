#!/usr/bin/env node

/**
 * create-product.js
 * 
 * Tool for creating new products in the workspace following methodology frameworks.
 * This tool ensures products are created with proper structure and methodology compliance.
 */

const fs = require('fs');
const path = require('path');
const readline = require('readline');

// Configuration
const WORKSPACE_ROOT = path.join(__dirname, '..');
const CONFIG_PATH = path.join(WORKSPACE_ROOT, 'config.json');
const TEMPLATES_PATH = path.join(WORKSPACE_ROOT, 'templates');
const PRODUCTS_PATH = path.join(WORKSPACE_ROOT, '../PRODUCTS');
const REGISTRY_PATH = path.join(WORKSPACE_ROOT, 'registry.json');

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

// Create readline interface
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

// Main function
async function main() {
  console.log('=== Product Creation Tool ===');
  console.log('This tool creates a new product following methodology frameworks.');
  console.log('All products must implement complete functionality per the selected methodology.');
  console.log('No PoCs, MVPs, or mock implementations are allowed.\n');

  // Check if command line arguments are provided
  const productName = process.argv[2];
  const methodologyChoice = process.argv[3];
  const description = process.argv.slice(4).join(' ') || 'No description provided';

  let finalProductName, selectedMethodology;

  if (productName) {
    // Use command line arguments
    finalProductName = productName;
    const supportedMethodologies = config.templates.supported_methodologies;

    if (methodologyChoice) {
      const methodIndex = parseInt(methodologyChoice) - 1;
      if (isNaN(methodIndex) || methodIndex < 0 || methodIndex >= supportedMethodologies.length) {
        console.log(`Invalid methodology choice. Using default: ${config.templates.default_methodology}`);
        selectedMethodology = config.templates.default_methodology;
      } else {
        selectedMethodology = supportedMethodologies[methodIndex];
      }
    } else {
      console.log(`No methodology specified. Using default: ${config.templates.default_methodology}`);
      selectedMethodology = config.templates.default_methodology;
    }
  } else {
    // Use interactive mode
    // Get product name
    const productName = await askQuestion('Enter product name: ');
    if (!productName) {
      console.error('Product name is required.');
      process.exit(1);
    }

    // Validate product name
    if (!/^[a-z0-9][a-z0-9_-]*[a-z0-9]$/.test(productName)) {
      console.error('Product name must contain only lowercase letters, numbers, hyphens, and underscores.');
      console.error('It must start and end with a letter or number.');
      process.exit(1);
    }

    // Check if product already exists
    const productPath = path.join(PRODUCTS_PATH, productName);
    if (fs.existsSync(productPath)) {
      console.error(`Product '${productName}' already exists at ${productPath}`);
      process.exit(1);
    }

    // Get methodology framework
    const supportedMethodologies = config.templates.supported_methodologies;
    console.log('\nAvailable methodologies:');
    supportedMethodologies.forEach((method, index) => {
      console.log(`${index + 1}. ${method}`);
    });

    const methodChoice = await askQuestion(`\nEnter methodology number (1-${supportedMethodologies.length}) [default: 1]: `);
    const methodIndex = parseInt(methodChoice) - 1;

    if (isNaN(methodIndex) || methodIndex < 0 || methodIndex >= supportedMethodologies.length) {
      console.log('Using default methodology: ' + config.templates.default_methodology);
      selectedMethodology = config.templates.default_methodology;
    } else {
      selectedMethodology = supportedMethodologies[methodIndex];
    }

    // Get product description
    const description = await askQuestion('Enter product description: ');
    finalProductName = productName;
  }

  // Validate product name
  if (!/^[a-z0-9][a-z0-9_-]*[a-z0-9]$/.test(finalProductName)) {
    console.error('Product name must contain only lowercase letters, numbers, hyphens, and underscores.');
    console.error('It must start and end with a letter or number.');
    process.exit(1);
  }

  // Check if product already exists
  const productPath = path.join(PRODUCTS_PATH, finalProductName);
  if (fs.existsSync(productPath)) {
    console.error(`Product '${finalProductName}' already exists at ${productPath}`);
    process.exit(1);
  }

  // Create product directory structure
  console.log(`\nCreating product '${finalProductName}' with methodology '${selectedMethodology}'...`);

  // Create product directory
  fs.mkdirSync(productPath, { recursive: true });

  // Create subdirectories
  const subdirs = ['src', 'docs', 'tests', '.methodology'];
  for (const dir of subdirs) {
    fs.mkdirSync(path.join(productPath, dir), { recursive: true });
  }

  // Copy template files based on selected methodology
  const templatePath = path.join(TEMPLATES_PATH, selectedMethodology, 'default');
  if (!fs.existsSync(templatePath)) {
    console.error(`Template path does not exist: ${templatePath}`);
    process.exit(1);
  }

  // Copy template files to product directory
  copyDirectory(templatePath, productPath);

  // Update PRODUCT.md with actual values
  const productMdPath = path.join(productPath, 'PRODUCT.md');
  if (fs.existsSync(productMdPath)) {
    let productMdContent = fs.readFileSync(productMdPath, 'utf8');

    // Replace placeholders
    productMdContent = productMdContent
      .replace(/\[Product Name\]/g, finalProductName)
      .replace(/\[Current Date\]/g, new Date().toISOString().split('T')[0])
      .replace(/\[Author Name\]/g, process.env.USER || 'qwen-platform')
      .replace(/\[Product Category\]/g, 'Product')
      .replace(/\[specific purpose\]/g, description);

    fs.writeFileSync(productMdPath, productMdContent);
  }

  // Create product-specific metadata file
  const productMetadata = {
    id: `product-${Date.now()}`,
    name: finalProductName,
    path: path.relative(WORKSPACE_ROOT, productPath),
    methodology: selectedMethodology,
    status: 'active',
    created: new Date().toISOString().split('T')[0],
    last_updated: new Date().toISOString().split('T')[0],
    description: description,
    dependencies: [],
    tags: []
  };

  // Add product to registry
  registry.products.push(productMetadata);

  // Write updated registry
  fs.writeFileSync(REGISTRY_PATH, JSON.stringify(registry, null, 2));

  console.log(`\nProduct '${finalProductName}' created successfully!`);
  console.log(`Location: ${productPath}`);
  console.log(`Methodology: ${selectedMethodology}`);
  console.log(`Added to registry: ${REGISTRY_PATH}`);

  if (productName) {
    // Running in non-interactive mode, close immediately
    rl.close();
  } else {
    rl.close();
  }
}

// Helper function to ask questions
function askQuestion(query) {
  return new Promise((resolve) => {
    rl.question(query, (answer) => {
      resolve(answer.trim());
    });
  });
}

// Helper function to copy directory
function copyDirectory(src, dest) {
  if (!fs.existsSync(src)) {
    return;
  }

  const items = fs.readdirSync(src);

  for (const item of items) {
    const srcPath = path.join(src, item);
    const destPath = path.join(dest, item);

    const stat = fs.statSync(srcPath);

    if (stat.isDirectory()) {
      fs.mkdirSync(destPath, { recursive: true });
      copyDirectory(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

// Run main function
main().catch(error => {
  console.error('Error creating product:', error);
  process.exit(1);
});