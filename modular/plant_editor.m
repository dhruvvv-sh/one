function plant_editor()
%PLANT_EDITOR Interactive serial plant builder with a conceptual 3D view.
% Click Add, click the canvas to place; select a node and drag to move it.
% Connect by selecting a source then a target. Run supports one serial chain.
nodes = struct('type',{},'pos',{}); edges = zeros(0,2); selected = 0; source = 0; dragging = false;
f = figure('Name','SWRO plant builder','NumberTitle','off','Color','w', ...
    'WindowButtonUpFcn',@release,'WindowButtonMotionFcn',@move);
ax = axes('Parent',f,'Position',[0.08 0.22 0.86 0.72]);
uicontrol(f,'Style','popupmenu','String',{'filter','pump','uf','ro'},'Units','normalized','Position',[.03 .08 .16 .06],'Tag','type');
uicontrol(f,'Style','pushbutton','String','Add at center','Units','normalized','Position',[.21 .08 .15 .06],'Callback',@addNode);
uicontrol(f,'Style','pushbutton','String','Connect selected','Units','normalized','Position',[.38 .08 .17 .06],'Callback',@connectNode);
uicontrol(f,'Style','pushbutton','String','Run and view 3D','Units','normalized','Position',[.57 .08 .18 .06],'Callback',@runPlant);
uicontrol(f,'Style','pushbutton','String','Delete selected','Units','normalized','Position',[.77 .08 .16 .06],'Callback',@deleteNode);
redraw();
    function addNode(~,~)
        names = {'filter','pump','uf','ro'}; h = findobj(f,'Tag','type');
        nodes(end+1) = struct('type',names{get(h,'Value')},'pos',[2+mod(numel(nodes),5)*2, 5]);
        selected = numel(nodes); redraw();
    end
    function selectNode(~,~,idx)
        selected = idx; dragging = true; redraw();
    end
    function move(~,~)
        if dragging && selected > 0 && isgraphics(ax)
            p = get(ax,'CurrentPoint'); nodes(selected).pos = max([0 0],min([12 10],p(1,1:2))); redraw();
        end
    end
    function release(~,~), dragging = false; end
    function connectNode(~,~)
        if selected == 0, return; end
        if source == 0
            source = selected;
        else
            if source ~= selected && ~ismember([source selected],edges,'rows')
                edges(end+1,:) = [source selected];
            end
            source = 0;
        end
        redraw();
    end
    function deleteNode(~,~)
        if selected == 0, return; end
        edges(any(edges==selected,2),:) = [];
        edges(edges>selected) = edges(edges>selected)-1;
        nodes(selected) = []; selected = 0; source = 0; redraw();
    end
    function redraw()
        cla(ax); hold(ax,'on'); axis(ax,[0 12 0 10]); grid(ax,'on');
        title(ax,'Drag nodes. Select source, press Connect; select target, press Connect.');
        for j=1:size(edges,1)
            a=nodes(edges(j,1)).pos; b=nodes(edges(j,2)).pos;
            quiver(ax,a(1),a(2),b(1)-a(1),b(2)-a(2),0,'Color',[.2 .4 .8],'LineWidth',2,'MaxHeadSize',0.3);
        end
        for j=1:numel(nodes)
            p=nodes(j).pos; col=[.3 .65 .85]; if j==selected, col=[1 .65 .2]; end
            rectangle(ax,'Position',[p(1)-.6 p(2)-.4 1.2 .8],'FaceColor',col, ...
                'ButtonDownFcn',{@selectNode,j});
            text(ax,p(1),p(2),sprintf('%s %d',upper(nodes(j).type),j),'HorizontalAlignment','center', ...
                'HitTest','off','Color','black');
        end
    end
    function runPlant(~,~)
        try
            n=numel(nodes);
            if n==0 || size(edges,1)~=n-1, error('Connect all components as one serial chain.'); end
            in=accumarray(edges(:,2),1,[n 1]); out=accumarray(edges(:,1),1,[n 1]);
            start=find(in==0); if numel(start)~=1 || any(in>1) || any(out>1), error('Only a single serial chain is supported.'); end
            order=start; while numel(order)<n
                next=edges(edges(:,1)==order(end),2);
                if numel(next)~=1 || any(order==next), error('Invalid chain.'); end
                order(end+1)=next; %#ok<AGROW>
            end
            components=cell(1,n);
            for k=1:n
                j=order(k); name=sprintf('%s %d',nodes(j).type,j);
                switch nodes(j).type
                    case 'filter', c=struct('name',name,'type','filter','loss',0.002,'removal',0.7);
                    case 'pump', c=struct('name',name,'type','pump','pressure',55.1,'efficiency',0.85);
                    case 'uf', c=struct('name',name,'type','uf','recovery',0.95,'rejection',0.99);
                    case 'ro', c=struct('name',name,'type','ro','recovery',0.48,'rejection',0.9957,'permeate_pressure',1);
                end
                components{k}=c;
            end
            feed=struct('flow',4213,'pressure',0.4,'temperature',25,'tds',34458,'tss',25);
            r=swro_run(feed,components);
            figure('Name','Plant 3D view','Color','w'); ax3=axes('Color','w','XColor','k','YColor','k','ZColor','k'); hold(ax3,'on'); grid(ax3,'on'); view(ax3,3);
            for k=1:n
                j=order(k); p=nodes(j).pos; [X,Y,Z]=cylinder(.4,20);
                surf(ax3,X+p(1),Y+p(2),Z,'EdgeColor','none');
                text(ax3,p(1),p(2),1.2,sprintf('%s\n%.1f m3/h',components{k}.name,r.steps(k).outlet.flow),'Color','k','BackgroundColor','w');
                if k>1, q=nodes(order(k-1)).pos; plot3(ax3,[q(1) p(1)],[q(2) p(2)],[.5 .5],'b-','LineWidth',2); end
            end
            xlabel(ax3,'X'); ylabel(ax3,'Y'); zlabel(ax3,'Height'); axis(ax3,'equal');
            title(ax3,sprintf('Product %.1f m3/h | %.1f mg/L | %.2f kWh/m3',r.product.flow,r.product.tds,r.specific_energy_kWh_m3));
        catch err
            errordlg(err.message,'Cannot run plant');
        end
    end
end
