#!/bin/sh
# PostToolUse (Edit|Write): after a change to the enclosure design inputs, remind Claude to refresh the 3D page.
f=$(jq -r '.tool_input.file_path // empty')
case "$f" in
  */design/blender/fusion_export/*|*/design/blender/scripts/build_enclosure_d.py|*/design/mockup/parts.json|*/design/blender/scripts/export_mockup.py)
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":"Enclosure design input changed: the 3D mockup page is now behind. Do not regenerate it unless the user asks (skill update-mockup); offer it before a design commit, which the git hook refuses with a stale GLB."}}'
    ;;
esac
exit 0
