import maya.cmds as cmds
import maya.mel as mel
import os

# function start Here
def export_selected_groups_as_alembic(start_frame=None, end_frame=None, export_path=None):
    # Load Alembic plugin if not loaded
    if not cmds.pluginInfo('AbcExport', query=True, loaded=True):
        try:
            cmds.loadPlugin('AbcExport')
            print("Alembic plugin loaded.")
        except Exception as e:
            cmds.error(f"Failed to load Alembic plugin: {e}")
            return

    # Frame range
    if start_frame is None:
        start_frame = int(cmds.playbackOptions(q=True, min=True))
    if end_frame is None:
        end_frame = int(cmds.playbackOptions(q=True, max=True))

    # Get selected groups
    selected_groups = cmds.ls(selection=True, type='transform')
    if not selected_groups:
        cmds.error(" No transform groups selected. Please select one or more groups.")
        return

    print(f"Exporting {len(selected_groups)} selected groups...")

    # Ask for export path
    if export_path is None:
        export_path = cmds.fileDialog2(fileMode=3, caption="Select Export Folder")
        if not export_path:
            cmds.error("No export path selected.")
            return
        export_path = export_path[0]

    export_path = export_path.replace('\\', '/')
    if not os.path.exists(export_path):
        os.makedirs(export_path)

    # Export each group as a separate Alembic file
    for group in selected_groups:
        group_short_name = group.split('|')[-1].replace(':', '_')  # Avoid namespace in filename
        abc_file = os.path.join(export_path, f"{group_short_name}.abc").replace('\\', '/')

        abc_command = (
            f'-frameRange {start_frame} {end_frame} '
            f'-uvWrite -worldSpace -writeVisibility -dataFormat ogawa '
            f'-includeCurves '
            f'-root {group} '
            f'-file "{abc_file}"'
        )

        # Escape MEL string quotes
        safe_command = abc_command.replace('"', '\\"')

        print(f"Exporting: {group} → {abc_file}")
        try:
            mel.eval(f'AbcExport -j "{safe_command}"')
        except RuntimeError as e:
            cmds.warning(f"Failed to export {group}: {e}")

    print("Export complete. Check folder:", export_path)

# Run this in the Script Editor after selecting your *_CUV_GRP groups:
    
    
# function name
export_selected_groups_as_alembic()
