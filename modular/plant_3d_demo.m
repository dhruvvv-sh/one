function plant_3d_demo()
%PLANT_3D_DEMO Visualize the example process as a conceptual 3D layout.
% Shapes and coordinates are illustrative and are not engineering drawings.
[result,~,~] = run_modular_demo();
n = numel(result.steps);
figure('Name','SWRO plant overview','Color','w');
ax = axes('Color','white','XColor',[0.15 0.15 0.15], ...
    'YColor',[0.15 0.15 0.15],'ZColor',[0.15 0.15 0.15]); hold(ax,'on'); grid(ax,'on'); view(ax,3);
xlabel(ax,'Plant length'); ylabel(ax,'Plant width'); zlabel(ax,'Height');
title(ax,'Conceptual plant layout');
colors = lines(n);
for i = 1:n
    x = (i-1)*3;
    [X,Y,Z] = cylinder(0.65,24);
    surf(ax,X+x,Y,Z*1.8,'FaceColor',colors(i,:), 'EdgeColor','none');
    step = result.steps(i);
    label = sprintf('%s\n%.1f m3/h',step.name,step.outlet.flow);
    text(ax,x,0,2.15,label,'HorizontalAlignment','center','Color',[0.1 0.1 0.1], ...
        'BackgroundColor','white','Margin',2);
    if i < n
        plot3(ax,[x+0.65 x+2.35],[0 0],[0.9 0.9],'-','Color',[0.2 0.4 0.8],'LineWidth',4);
    end
end
axis(ax,'equal'); axis(ax,'vis3d');
end
