% Load chain statistics saved by A_02
try
    load('MT_TD_Chain_Stat_info.mat');
catch
    try
        load('DC_TD_Chain_Stat_info.mat');
    catch
        load('MT_DC_TD_Chain_Stat_info.mat');
    end
end

% Convert depth from metres to km if needed
if S.zPlot(end) > 1000
    S.zPlot = S.zPlot / 1000;
end

t = tiledlayout(1,3,'TileSpacing','loose','Padding','loose');

% ============================================================
% SUBPLOT 1
% ============================================================

nexttile

S.posteriorPDF(log10(S.posteriorPDF) < -2) = NaN;
plotPDF = log10(S.posteriorPDF);
plotPDF(~isfinite(plotPDF)) = NaN;
h = pcolor(S.rhoPlot,S.zPlot,plotPDF);
set(h,'EdgeColor','none')

hold on

stairs(S.p5,S.zPlot,'-r','linewidth',1)
stairs(S.p95,S.zPlot,'-r','linewidth',1)

[~, station] = fileparts(pwd);

proj_root = fileparts(fileparts(mfilename('fullpath')));

m1d_candidates = { ...
    fullfile(proj_root, 'data', [station, '_model_1D.mat']), ...
    fullfile(proj_root, 'data', 'model_1D', [station, '_model_1D.mat'])
};

m1d_file = '';

for ii = 1:numel(m1d_candidates)

    if exist(m1d_candidates{ii}, 'file')

        m1d_file = m1d_candidates{ii};

        break;

    end
end

if ~isempty(m1d_file)

   load(m1d_file, 'model_1D')

   plotModel1D(model_1D)

else

   fprintf('  [A_03] no reference 1D model found for %s\n', station);

end

xlabel('log(\rho) (ohm-m)','FontSize',13)

ylabel('Depth (Km)','FontSize',13)

set(gca,'YDir','reverse','Xtick',-1:1:5)

ylim([0 350])

set(gca,'FontSize',12)

c = colorbar;
c.Title.String = 'log_{10}(PDF)';
c.Title.FontSize = 12;

% ============================================================
% SUBPLOT 2
% ============================================================

nexttile

kPDF = sum(S.kSamples,2,'omitnan') ./ ...
       (sum(S.kSamples(:),'omitnan') * S.dz);

kPrior = mean(kPDF);

kPDF(1) = 0;

plot(kPDF,S.zPlot(1:end-1),'linewidth',2)

hold on

plot([kPrior kPrior], ...
     [S.zPlot(2) S.zPlot(end-1)], ...
     '--k')

set(gca,'YDir','reverse')

set(gca,'FontSize',12)

ylim([0 350])

ylabel('Depth (Km)','FontSize',13)

xlabel('probability density','FontSize',13)

% ============================================================
% SUBPLOT 3
% ============================================================

nexttile

histogram(ngrid,'Normalization','pdf')

xlabel('# of subsurface layers','FontSize',13)

ylabel('probability density','FontSize',13)

set(gca,'FontSize',12)