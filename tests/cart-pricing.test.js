const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function loadCart(saved, product) {
  let stored = JSON.stringify(saved);
  const ctx = {
    Products: { findById: id => id === product.id ? product : undefined },
    localStorage: { getItem: () => stored, setItem: (_, value) => { stored = value; } },
    document: { querySelectorAll: () => [] },
    Toast: { show() {} }
  };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync('assets/js/cart.js', 'utf8') + '\nglobalThis.cart = Cart;', ctx);
  return { cart: ctx.cart, stored: () => JSON.parse(stored) };
}

test('saved carts use current catalog prices and preserve quantities', () => {
  const { cart } = loadCart([{ itemId: 1, productId: 'PT-005', quantity: 1, price: 55, variant: null }], { id: 'PT-005', price: 75 });
  assert.equal(cart.get()[0].price, 75);
  assert.equal(cart.get()[0].quantity, 1);
  assert.equal(cart.subtotal(), 75);
  assert.equal(cart.shipping(), 0);
  assert.equal(cart.total(), 75);
  cart.setShippingMethod('express');
  assert.equal(cart.total(), 89.99);
});

test('saved variant price refreshes from catalog and increasing quantity uses refreshed price', () => {
  const product = { id: 'OPTION', price: 20, variants: [{ name: 'Large', price: 79 }] };
  const { cart, stored } = loadCart([{ itemId: 1, productId: 'OPTION', quantity: 1, price: 65, variant: { name: 'Large', price: 65 } }], product);
  assert.equal(cart.get()[0].price, 79);
  assert.equal(cart.get()[0].variant.price, 79);
  cart.add('OPTION', 1, { name: 'Large', price: 79 });
  assert.equal(cart.get().length, 1);
  assert.equal(cart.get()[0].quantity, 2);
  assert.equal(stored()[0].price, 79);
});
