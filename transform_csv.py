import pandas as pd
import json
import os
from datetime import datetime

def transform_merged_to_asos_format():
    """
    Transform the merged_products CSV to match the structure of products_asos CSV
    """
    # Load both CSV files
    merged_df = pd.read_csv('merged_products_20250805_153934.csv')
    
    # Check if products_asos.csv exists for reference
    try:
        asos_df = pd.read_csv('products_asos.csv')
        print(f"ASOS CSV columns: {list(asos_df.columns)}")
    except:
        print("products_asos.csv not found, using predefined structure")
    
    print(f"Merged CSV columns: {list(merged_df.columns)}")
    print(f"Found {len(merged_df)} products in merged CSV")
    
    # Create a new DataFrame with the desired structure
    new_data = []
    
    for _, row in merged_df.iterrows():
        # Extract values from the merged CSV
        name = row.get('name', '')
        brand = row.get('brand', '')
        price = row.get('price', 0)
        description = row.get('description', '')
        product_url = row.get('product_url', '')
        image_url = row.get('image_url', '')
        product_id = row.get('product_id', '')
        color = row.get('color', '')
        fit = row.get('fit', '')
        rating = row.get('rating', '')
        tags = row.get('tags', '')
        
        # Create a structured description in JSON format
        desc_json = [
            {'Product Details': f"{name} by {brand}. {description}. Product Code: {product_id}"},
            {'Brand': f"{brand} - Quality products for your lifestyle."},
        ]
        
        if fit:
            desc_json.append({'Size & Fit': fit})
            
        # Add care instructions if available
        desc_json.append({'Look After Me': 'Machine wash according to instructions on care label'})
        
        # Add material info if available
        desc_json.append({'About Me': f"Quality materials designed for performance and comfort."})
        
        # Create a list of images (use the same image URL multiple times if only one is available)
        images = [image_url] * 5 if image_url else []
        
        # Determine category - use tags or brand as fallback
        category = tags if tags else f"{brand} {name}"
        
        # Create size options
        sizes = "S,M,L,XL"
        
        # Create a new row with the ASOS structure
        new_row = {
            'url': product_url,
            'name': name,
            'size': sizes,
            'category': category,
            'price': price,
            'color': color,
            'sku': product_id if product_id else f"SKU{hash(name) % 10000000:07d}",
            'description': json.dumps(desc_json),
            'images': json.dumps(images)
        }
        
        new_data.append(new_row)
    
    # Create a new DataFrame with the transformed data
    new_df = pd.DataFrame(new_data)
    
    # Save the transformed data to a new CSV file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'transformed_products_{timestamp}.csv'
    new_df.to_csv(output_file, index=False)
    print(f"Transformed CSV saved as {output_file}")
    
    return output_file

if __name__ == "__main__":
    output_file = transform_merged_to_asos_format()
    print(f"Transformation complete. New file: {output_file}")
