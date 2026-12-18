import Foundation
import XCTest
@testable import MacTuner

private struct Contract: Decodable {
    struct Codec: Decodable {
        let name: String
        let bits: Int
        let signed: Bool
        let lsbFirst: Bool
        let isFloat: Bool
        let raw: Double
        let bytes: [UInt8]
    }

    struct Expression: Decodable {
        let equation: String
        let raw: Double
        let value: Double
    }

    struct Interpolation: Decodable {
        let axis: [Double]
        let values: [Double]
    }

    struct CRC32: Decodable {
        let input: String
        let expected: UInt32
    }

    struct XDF: Decodable {
        let itemCount: Int
        let regionSize: Int
        let title: String
        let row: Int
        let column: Int
        let offset: Int
    }

    let codec: [Codec]
    let expression: Expression
    let interpolation: Interpolation
    let crc32: CRC32
    let xdf: XDF
}

final class EngineTests: XCTestCase {
    private let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent()

    func testSharedCodecContract() throws {
        let cell = Cell(r: 0, c: 0)
        for vector in try contract().codec {
            let layout = DataLayout(address: 1, bits: vector.bits, signed: vector.signed,
                                    lsbFirst: vector.lsbFirst, columnMajor: false, isFloat: vector.isFloat,
                                    rows: 1, cols: 1)
            XCTAssertEqual(BinCodec.encode(layout, raw: vector.raw), vector.bytes, vector.name)
            XCTAssertEqual(BinCodec.raw(layout, cell, in: [0xAA] + vector.bytes), vector.raw, vector.name)
            XCTAssertNil(BinCodec.raw(layout, cell, in: vector.bytes), vector.name)
        }
    }

    func testSharedMathContract() throws {
        let vectors = try contract()
        let formula = vectors.expression
        let expression = try XCTUnwrap(Expr.parse(formula.equation))
        XCTAssertEqual(expression.eval(formula.raw), formula.value, accuracy: 1e-9)
        XCTAssertNil(Expr.parse("X + ("))

        let row = vectors.interpolation
        let cells = row.axis.indices.map { Cell(r: 0, c: $0) }
        let result = TableOps.interpolate(Set(cells), .horizontal, value: { cell in
            if cell == cells.first { return row.values.first }
            if cell == cells.last { return row.values.last }
            return nil
        }, hPos: { row.axis[$0.c] }, vPos: { _ in 0 })
        XCTAssertEqual(cells.compactMap { result[$0] }, row.values)

        XCTAssertEqual(ChecksumMath.crc32(Array(vectors.crc32.input.utf8)[...]), vectors.crc32.expected)
        XCTAssertEqual(UnitConverter.toDisplay(100, xdfUnit: "°C", system: .imperial), 212, accuracy: 1e-9)
    }

    func testSharedXDFContract() throws {
        let expected = try contract().xdf
        let source = root.appendingPathComponent("Samples/all_datatypes.xdf")
        let original = try XDFParser.load(source)
        let exported = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: exported) }
        try XDFWriter.serialize(original).write(to: exported, atomically: true, encoding: .utf8)
        for definition in [original, try XDFParser.load(exported)] {
            XCTAssertEqual(definition.items.count, expected.itemCount)
            XCTAssertEqual(definition.regionSize, expected.regionSize)
            let item = try XCTUnwrap(definition.items.first { $0.title == expected.title })
            XCTAssertEqual(item.data.offset(Cell(r: expected.row, c: expected.column)), expected.offset)
        }
        let mixedText = """
        <XDFFORMAT><XDFHEADER><deftitle>Map &amp; <![CDATA[axes <1>]]></deftitle></XDFHEADER></XDFFORMAT>
        """
        try mixedText.write(to: exported, atomically: true, encoding: .utf8)
        XCTAssertEqual(try XDFParser.load(exported).title, "Map & axes <1>")
        try "<not-an-xdf/>".write(to: exported, atomically: true, encoding: .utf8)
        XCTAssertThrowsError(try XDFParser.load(exported))
    }

    @MainActor
    func testBinaryEditUndoAndRedoPreserveUntouchedBytes() async throws {
        let file = FileManager.default.temporaryDirectory.appendingPathComponent("\(UUID().uuidString).bin")
        defer { try? FileManager.default.removeItem(at: file) }
        let original: [UInt8] = [0xAA, 0x10, 0x00, 0xBB]
        try Data(original).write(to: file)
        let model = AppModel(restorePrevious: false)
        model.openBin(file)
        XCTAssertEqual(model.bin, original)

        let layout = DataLayout(address: 1, bits: 16, signed: false, lsbFirst: true,
                                columnMajor: false, isFloat: false, rows: 1, cols: 1)
        let item = XDFItem(id: 0, title: "Synthetic value", description: "", categories: [],
                           kind: .constant, data: layout, scaling: .identity)
        let patches = BinCodec.patches(.set(258), item: item, cells: [Cell(r: 0, c: 0)], bin: model.bin, compare: nil)
        let changed: [UInt8] = [0xAA, 0x02, 0x01, 0xBB]
        model.applyExternalPatches(patches)
        XCTAssertEqual(model.bin, changed)
        model.undo()
        XCTAssertEqual(model.bin, original)
        model.redo()
        XCTAssertEqual(model.bin, changed)
    }

    func testVersionOneProjectRoundTrip() throws {
        let file = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: file) }
        let legacy = """
        {
          "formatVersion":1, "savedAt":"2020-01-01T00:00:00Z",
          "binName":"synthetic.bin", "binBase64":"AAL/", "extraCompares":[],
          "mapNotes":{"byKey":{},"byTitle":{}}, "history":[], "snapshots":[],
          "favorites":[], "lockedItems":[], "safeRanges":{}
        }
        """
        try legacy.write(to: file, atomically: true, encoding: .utf8)
        let project = try MacTunerProject.load(from: file)
        let bytes = try XCTUnwrap(project.binBase64.flatMap { Data(base64Encoded: $0) })
        XCTAssertEqual(Array(bytes), [0, 2, 255])
        XCTAssertNil(project.compareBase64)
        try MacTunerProject.save(project, to: file)
        let saved = try MacTunerProject.load(from: file)
        XCTAssertEqual(saved.formatVersion, 1)
        XCTAssertEqual(saved.binName, project.binName)
        XCTAssertEqual(saved.binBase64, project.binBase64)
    }

    private func contract() throws -> Contract {
        try JSONDecoder().decode(Contract.self, from: Data(contentsOf: root.appendingPathComponent("Tests/Fixtures/parity.json")))
    }
}
