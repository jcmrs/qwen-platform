# AI Assistant Context for qwen-platform Workspace

## Overview
This workspace contains the infrastructure for managing multiple products using different methodology frameworks. All products must follow complete methodology implementation - no PoCs, MVPs, or mock implementations are allowed.

## Workspace Structure
- `WORKSPACE/` - Contains workspace management tools, templates, and configuration
- `PRODUCTS/` - Contains individual, isolated products
- `methodology/` - Contains methodology frameworks (general, utcp, etc.)
- `UPSTREAM/` - Contains reference repositories
- `.docs/` - Contains documentation

## Product Creation
When creating products:
1. Use the `create-product.js` tool
2. Select the appropriate methodology framework (methodology-general or methodology-utcp)
3. Implement the complete functionality per the selected methodology
4. Do NOT create partial implementations, PoCs, or MVPs
5. Follow the Document_Validation_Protocol for all documentation

## Methodology Frameworks
- `methodology-general`: Universal framework for complex system design
- `methodology-utcp`: UTCP-specific application of the general methodology
- Products can specify which methodology they follow in their metadata

## Product Isolation
Each product in PRODUCTS/ is completely self-contained and portable. Products must not rely on shared resources that could break portability.

## Validation Requirements
All products and their documentation must pass validation against:
- Document_Validation_Protocol.md
- Methodology_Validation_Protocol.md
- Applicable methodology framework requirements