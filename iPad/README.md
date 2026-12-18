# MacTuner for iPad

`MacTunerPadApp.swift` is the iPadOS companion app for reviewing maps, inspecting diffs, and making quick edits on the road via Files / iCloud Drive.

## Building in Xcode

Install [XcodeGen](https://github.com/yonaskolb/XcodeGen), then from the repository root:

```sh
xcodegen generate --spec iPad/project.yml --project iPad
xcodebuild -project iPad/MacTunerPad.xcodeproj -scheme MacTunerPad \
  -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

To run interactively, open the generated project and select an iPad simulator. The project targets iPadOS 17+. Edit `iPad/project.yml` when adding shared sources and regenerate the project; the generated `.xcodeproj` is ignored.
