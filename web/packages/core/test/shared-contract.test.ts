/// <reference types="vite/client" />

import { describe, expect, it } from 'vitest';
import fixture from '../../../../Tests/Fixtures/parity.json';
import xml from '../../../../Samples/all_datatypes.xdf?raw';
import {
  applyPatches, BinCodec, cellKey, cellOffset, crc32, Expr, parseProject,
  parseXDF, serializeProject, serializeXDF, TableOps, toDisplayUnit,
} from '../src';

describe('Swift/TypeScript shared contract', () => {
  it.each(fixture.codec)('encodes and decodes $name', ({ bits, signed, lsbFirst, isFloat, raw, bytes }) => {
    const layout = { address: 1, bits, signed, lsbFirst, isFloat, columnMajor: false, rows: 1, cols: 1 };
    const cell = { r: 0, c: 0 };
    expect(Array.from(BinCodec.encode(layout, raw))).toEqual(bytes);
    expect(BinCodec.raw(layout, cell, new Uint8Array([0xaa, ...bytes]))).toBe(raw);
    expect(BinCodec.raw(layout, cell, new Uint8Array(bytes))).toBeNull();
  });

  it('evaluates scaling, interpolation, unit conversion and CRC32', () => {
    const { expression, interpolation, crc32: checksum } = fixture;
    expect(Expr.parse(expression.equation)?.eval(expression.raw)).toBeCloseTo(expression.value);
    expect(Expr.parse('X + (')).toBeNull();
    const cells = interpolation.axis.map((_, c) => ({ r: 0, c }));
    const last = cells.length - 1;
    const points = new Map([[0, interpolation.values[0]], [last, interpolation.values[last]]]);
    const result = TableOps.interpolate(new Set(cells.map(cellKey)), 'horizontal',
      ({ c }) => points.get(c) ?? null, ({ c }) => interpolation.axis[c], () => 0);
    expect(cells.map((cell) => result.get(cellKey(cell)))).toEqual(interpolation.values);
    expect(crc32(new TextEncoder().encode(checksum.input))).toBe(checksum.expected);
    expect(toDisplayUnit(100, '°C', 'imperial')).toBeCloseTo(212);
  });

  it('imports and exports the synthetic XDF with the same column-major layout', () => {
    const initial = parseXDF(xml);
    const expected = fixture.xdf;
    for (const definition of [initial, parseXDF(serializeXDF(initial))]) {
      expect(definition.items).toHaveLength(expected.itemCount);
      const item = definition.items.find(({ title }) => title === expected.title);
      expect(item).toBeDefined();
      expect(cellOffset(item!.data, { r: expected.row, c: expected.column })).toBe(expected.offset);
    }
  });
});

it('edits only the intended bytes and can reverse the patch', () => {
  const original = new Uint8Array([0xaa, 0x10, 0x00, 0xbb]);
  const patch = { offset: 1, old: new Uint8Array([0x10, 0x00]), next: new Uint8Array([0x02, 0x01]) };
  const edited = applyPatches(original, [patch]);
  expect(Array.from(edited)).toEqual([0xaa, 0x02, 0x01, 0xbb]);
  expect(Array.from(original)).toEqual([0xaa, 0x10, 0x00, 0xbb]);
  expect(applyPatches(edited, [{ offset: patch.offset, old: patch.next, next: patch.old }])).toEqual(original);
});

it('reopens a minimal legacy project and preserves its binary when saved', () => {
  const legacy = '{"version":1,"savedAt":"2020-01-01T00:00:00Z","binName":"synthetic.bin","binBase64":"AAL/"}';
  const project = parseProject(legacy);
  expect(Array.from(project.bin)).toEqual([0, 2, 255]);
  expect(project.compareBin).toBeNull();
  const saved = parseProject(serializeProject(project));
  expect(saved.binName).toBe(project.binName);
  expect(saved.bin).toEqual(project.bin);
  expect(() => parseProject('{"version":1}')).toThrow('missing binary payload');
});
