// Public catalogue notes for the three reviewed Option 02 suppliers.
// Each match requires an exact product, catalogue or discovery URL. These
// snapshots are display information and never enter the case evidence index.
export const supplierCatalogue = [
  {
    name: 'Merchlist',
    discovery: ['https://themerchlist.com/product-category/tshirts-polos'],
    product: 'https://themerchlist.com/custom-tshirts/',
    photo: {
      asset: 'merchlist.webp',
      original: 'https://themerchlist.com/wp-content/uploads/2023/04/t-shirt-short-sleeve-with-400x400.png',
      alt: 'Custom short-sleeve T-shirt from Merchlist',
    },
    area: ['Ajman Industrial Area, Ajman', 'Factory address', 'https://themerchlist.com/contact/'],
    offering: ['Short-sleeve, oversized, dry-fit and kids’ tees', 'Product page'],
    branding: ['Custom logo and artwork printing', 'Product page'],
    minimum: ['1 shirt advertised', 'Product page'],
    delivery: ['Worldwide shipping advertised', 'Product page'],
  },
  {
    name: 'T-Shirts Agency',
    discovery: ['https://tshirtsagency.com/'],
    product: 'https://tshirtsagency.com/portfolio/t-shirt/',
    photo: {
      asset: 't-shirts-agency.webp',
      original: 'https://tshirtsagency.com/wp-content/uploads/2024/09/T-Shirt.png',
      alt: 'Custom T-shirt from T-Shirts Agency',
    },
    area: ['Al Quoz Industrial Area 3, Dubai', 'Warehouse address', 'https://tshirtsagency.com/contact-us/'],
    offering: ['Polo, round-neck and V-neck tees', 'Product page'],
    branding: ['Custom graphics and text', 'Product page'],
    delivery: ['Dubai, Sharjah and Ajman listed', 'Delivery details', 'https://tshirtsagency.com/'],
  },
  {
    name: 'Dubai T-Shirts Hub',
    discovery: ['https://www.dubaitshirtshub.com/t-shirt-factory-dubai'],
    product: 'https://www.dubaitshirtshub.com/printed-t-shirts',
    photo: {
      asset: 'dubai-t-shirts-hub.webp',
      original: 'https://www.dubaitshirtshub.com/assets/images/printed-t-shirts-images/printed-t-shirts-image-7.webp',
      alt: 'Printed T-shirt from Dubai T-Shirts Hub',
    },
    area: ['Ajman production · Dubai office', 'Product page'],
    offering: ['Custom printed tees', 'Product page'],
    branding: ['Screen, digital and heat-transfer printing', 'Product page'],
  },
];

export const supplierCatalogueChecked = '17 Nov 2026';

// Display-only prices verified on these exact supplier product pages on 17 Nov 2026.
export const supplierPriceSnapshots = new Map([
  ['https://takeit.ae/en/products/ceramic-mug', 'From AED 7 / piece'],
  ['https://ribbonandseal.com/product/matte-two-tone-ceramic-mug-350ml', 'Under AED 25 / piece'],
  ['https://www.ribbonandseal.com/product/matte-two-tone-ceramic-mug-350ml', 'Under AED 25 / piece'],
]);
