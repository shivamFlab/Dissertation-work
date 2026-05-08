% Run post-processing (figures only) for the top-5 selected thesis stations.
% Regenerates: convergence, posterior, logposterior, noise, crossplot JPEGs.
% Does NOT re-run the inversion — only reads existing chain files.

clc; close all;

TOP5 = {'IAL37_05', 'IAJ39_05', 'ILQ44_05', 'GAX54_05'}; 
% TOP5 = {'SYN_3L_05'}; // synthetic


base = fileparts(mfilename('fullpath'));
proc = fullfile(base, 'Process_All_Chains');
addpath(proc);

inv_root = fullfile(base, 'output', 'inversions');
res_root = fullfile(base, 'output', 'results');
if ~exist(res_root, 'dir'); mkdir(res_root); end

for k = 1:length(TOP5)
    station    = TOP5{k};
    inv_folder = fullfile(inv_root, station);
    res_folder = fullfile(res_root, station);

    if ~exist(inv_folder, 'dir')
        fprintf('  SKIP %s: inversion folder not found\n', station);
        continue;
    end
    if ~exist(res_folder, 'dir'); mkdir(res_folder); end

    fprintf('\n===== Processing station: %s =====\n', station);

    addpath(inv_folder);
    cd(res_folder);
    close all;

    % --- A_01 : chain convergence
    try
        cd(res_folder);
        run_script('A_01_see_chain_convergence');
        cd(res_folder);
        annotate_and_save(gcf, station, 'convergence', res_folder);
    catch ME
        fprintf('  A_01 failed: %s\n', ME.message);
    end
    close all;

    % --- A_02 : process chains (no figure)
    try
        cd(res_folder);
        run_script('A_02_process_chains');
        cd(res_folder);
    catch ME
        fprintf('  A_02 failed: %s\n', ME.message);
        rmpath(inv_folder);
        continue;
    end

    % --- A_03 : posterior (linear depth)
    try
        cd(res_folder);
        run_script('A_03_plot_posteriori_3_things');
        cd(res_folder);
        annotate_and_save(gcf, station, 'posterior', res_folder);
    catch ME
        fprintf('  A_03 failed: %s\n', ME.message);
    end
    close all;

    % --- A_04 : noise diagnostic
    try
        cd(res_folder);
        run_script('A_04_plot_noise');
        cd(res_folder);
        annotate_and_save(gcf, station, 'noise', res_folder);
    catch ME
        fprintf('  A_04 failed: %s\n', ME.message);
    end
    close all;

    % --- Z_03 : posterior (log depth)
    try
        cd(res_folder);
        run_script('Z_03_plot_posteriori_3_things');
        cd(res_folder);
        annotate_and_save(gcf, station, 'logposterior', res_folder);
    catch ME
        fprintf('  Z_03 failed: %s\n', ME.message);
    end
    close all;

    % --- AB_01 : cross plots
    try
        cd(res_folder);
        run_script('AB_01_cross_plots_3_layer');
        cd(res_folder);
        annotate_and_save(gcf, station, 'crossplot', res_folder);
    catch ME
        fprintf('  AB_01 failed: %s\n', ME.message);
    end
    close all;

    % Remove generic-named JPEGs left by individual scripts
    generic_jpegs = { ...
        'MT_TD_Chain.jpg', 'DC_TD_Chain.jpg', 'MT_DC_TD_Chain.jpg', ...
        'MT_Post_image.jpg', 'DC_Post_image.jpg', ...
        'MT_LogPost_image.jpg', 'DC_LogPost_image.jpg', 'MT_DC_LogPost_image.jpg', ...
        'MT_noise_image.jpg', 'DC_noise_image.jpg', ...
        'Cross_Plot_3layer.jpg'};
    for gi = 1:numel(generic_jpegs)
        gp = fullfile(res_folder, generic_jpegs{gi});
        if exist(gp, 'file'); delete(gp); end
    end

    rmpath(inv_folder);
end

cd(base);
fprintf('\nDone. Results saved to: %s\n', res_root);

% ── helpers ──────────────────────────────────────────────────────────────────
function run_script(scriptname)
    eval(scriptname);
end

function annotate_and_save(figh, station, tag, res_folder)
    if ~isgraphics(figh); return; end
    figure(figh);
    try
        sgtitle(station, 'Interpreter', 'none', 'FontWeight', 'bold');
    catch
    end
    fname = sprintf('%s_%s', station, tag);
    print(figh, fullfile(res_folder, fname), '-djpeg', '-r300');
end
