// TimeGenie D3.js Charts

class TimeGenieCharts {
    constructor() {
        this.colors = {
            deep: '#3b82f6',
            shallow: '#94a3b8',
            grid: '#e2e8f0',
            text: '#64748b'
        };
        this.margin = { top: 20, right: 30, bottom: 40, left: 50 };
    }

    clearChart(containerId) {
        d3.select(`#${containerId}`).selectAll('*').remove();
    }

    getChartDimensions(containerId) {
        const container = d3.select(`#${containerId}`);
        const width = container.node().getBoundingClientRect().width;
        const height = 300;
        
        return {
            width: width - this.margin.left - this.margin.right,
            height: height - this.margin.top - this.margin.bottom
        };
    }

    renderWeeklyChart(data) {
        this.clearChart('main-chart');
        const dims = this.getChartDimensions('main-chart');
        
        const svg = d3.select('#main-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process data for stack bar chart
        const dailyData = data.daily_breakdown.map(d => ({
            day: d.day_name,
            deep: d.deep_hours,
            shallow: d.shallow_hours,
            total: d.total_hours
        }));

        // Scales
        const x = d3.scaleBand()
            .range([0, dims.width])
            .domain(dailyData.map(d => d.day))
            .padding(0.1);

        const y = d3.scaleLinear()
            .range([dims.height, 0])
            .domain([0, d3.max(dailyData, d => d.total)]);

        // Create stacked data
        const stackedData = dailyData.map(d => ({
            day: d.day,
            deep: d.deep,
            deep_start: 0,
            deep_end: d.deep,
            shallow: d.shallow,
            shallow_start: d.deep,
            shallow_end: d.deep + d.shallow
        }));

        // Tooltip
        const tooltip = this.createTooltip();

        // Deep work bars
        svg.selectAll('.bar-deep')
            .data(stackedData)
            .enter().append('rect')
            .attr('class', 'bar bar-deep')
            .attr('x', d => x(d.day))
            .attr('y', d => y(d.deep_end))
            .attr('width', x.bandwidth())
            .attr('height', d => y(d.deep_start) - y(d.deep_end))
            .attr('fill', this.colors.deep)
            .on('mouseover', (event, d) => {
                tooltip.style('opacity', 1);
                tooltip.html(`${d.day}<br/>Deep work: ${d.deep.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', () => {
                tooltip.style('opacity', 0);
            });

        // Shallow work bars
        svg.selectAll('.bar-shallow')
            .data(stackedData)
            .enter().append('rect')
            .attr('class', 'bar bar-shallow')
            .attr('x', d => x(d.day))
            .attr('y', d => y(d.shallow_end))
            .attr('width', x.bandwidth())
            .attr('height', d => y(d.shallow_start) - y(d.shallow_end))
            .attr('fill', this.colors.shallow)
            .on('mouseover', (event, d) => {
                tooltip.style('opacity', 1);
                tooltip.html(`${d.day}<br/>Shallow work: ${d.shallow.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', () => {
                tooltip.style('opacity', 0);
            });

        // X axis
        svg.append('g')
            .attr('class', 'x axis')
            .attr('transform', `translate(0,${dims.height})`)
            .call(d3.axisBottom(x))
            .append('text')
            .attr('class', 'axis-label')
            .attr('x', dims.width / 2)
            .attr('y', 35)
            .style('text-anchor', 'middle')
            .text('Day');

        // Y axis
        svg.append('g')
            .attr('class', 'y axis')
            .call(d3.axisLeft(y))
            .append('text')
            .attr('class', 'axis-label')
            .attr('transform', 'rotate(-90)')
            .attr('y', -35)
            .attr('x', -dims.height / 2)
            .style('text-anchor', 'middle')
            .text('Hours');

        // Grid
        this.addGrid(svg, y, dims);
    }

    renderMonthlyChart(data) {
        this.clearChart('main-chart');
        const dims = this.getChartDimensions('main-chart');
        
        const svg = d3.select('#main-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process data for the last 30 days
        const today = new Date();
        const thirtyDaysAgo = new Date(today.getTime() - 30 * 24 * 60 * 60 * 1000);
        
        const dailyData = data.daily_breakdown
            .filter(d => new Date(d.date) >= thirtyDaysAgo)
            .map(d => ({
                date: new Date(d.date),
                day: d.date.split('-')[2], // Day of month
                deep: d.deep_hours,
                shallow: d.shallow_hours,
                total: d.total_hours
            }));

        // Scales
        const x = d3.scaleTime()
            .range([0, dims.width])
            .domain(d3.extent(dailyData, d => d.date));

        const y = d3.scaleLinear()
            .range([dims.height, 0])
            .domain([0, d3.max(dailyData, d => d.total)]);

        // Create stacked area data
        const stack = d3.stack()
            .keys(['deep', 'shallow'])
            .order(d3.stackOrderNone)
            .offset(d3.stackOffsetNone);

        const stackedData = stack(dailyData);

        // Area generators
        const area = d3.area()
            .x(d => x(d.data.date))
            .y0(d => y(d[0]))
            .y1(d => y(d[1]))
            .curve(d3.curveMonotoneX);

        // Tooltip
        const tooltip = this.createTooltip();

        // Deep work area
        svg.append('path')
            .datum(stackedData[0])
            .attr('fill', this.colors.deep)
            .attr('d', area)
            .style('opacity', 0.8);

        // Shallow work area
        svg.append('path')
            .datum(stackedData[1])
            .attr('fill', this.colors.shallow)
            .attr('d', area)
            .style('opacity', 0.8);

        // X axis
        svg.append('g')
            .attr('class', 'x axis')
            .attr('transform', `translate(0,${dims.height})`)
            .call(d3.axisBottom(x).tickFormat(d3.timeFormat('%m/%d')));

        // Y axis
        svg.append('g')
            .attr('class', 'y axis')
            .call(d3.axisLeft(y));

        // Grid
        this.addGrid(svg, y, dims);
    }

    renderYearlyChart(data) {
        this.clearChart('main-chart');
        const dims = this.getChartDimensions('main-chart');
        
        const svg = d3.select('#main-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process monthly data
        const monthlyData = data.monthly_totals.map(d => ({
            month: new Date(2024, d.month - 1, 1), // Using 2024 as dummy year
            month_name: d.month === 1 ? 'Jan' : d.month === 2 ? 'Feb' : d.month === 3 ? 'Mar' : 
                       d.month === 4 ? 'Apr' : d.month === 5 ? 'May' : d.month === 6 ? 'Jun' :
                       d.month === 7 ? 'Jul' : d.month === 8 ? 'Aug' : d.month === 9 ? 'Sep' :
                       d.month === 10 ? 'Oct' : d.month === 11 ? 'Nov' : 'Dec',
            deep: d.deep_hours,
            shallow: d.shallow_hours,
            total: d.total_hours
        }));

        // Scales
        const x = d3.scaleBand()
            .range([0, dims.width])
            .domain(monthlyData.map(d => d.month_name))
            .padding(0.1);

        const y = d3.scaleLinear()
            .range([dims.height, 0])
            .domain([0, d3.max(monthlyData, d => d.total)]);

        // Create stacked data
        const stackedData = monthlyData.map(d => ({
            month: d.month_name,
            deep: d.deep,
            deep_start: 0,
            deep_end: d.deep,
            shallow: d.shallow,
            shallow_start: d.deep,
            shallow_end: d.deep + d.shallow
        }));

        // Tooltip
        const tooltip = this.createTooltip();

        // Deep work bars
        svg.selectAll('.bar-deep')
            .data(stackedData)
            .enter().append('rect')
            .attr('class', 'bar bar-deep')
            .attr('x', d => x(d.month))
            .attr('y', d => y(d.deep_end))
            .attr('width', x.bandwidth())
            .attr('height', d => y(d.deep_start) - y(d.deep_end))
            .attr('fill', this.colors.deep)
            .on('mouseover', (event, d) => {
                tooltip.style('opacity', 1);
                tooltip.html(`${d.month}<br/>Deep: ${d.deep.toFixed(1)}h<br/>Shallow: ${d.shallow.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', () => {
                tooltip.style('opacity', 0);
            });

        // Shallow work bars
        svg.selectAll('.bar-shallow')
            .data(stackedData)
            .enter().append('rect')
            .attr('class', 'bar bar-shallow')
            .attr('x', d => x(d.month))
            .attr('y', d => y(d.shallow_end))
            .attr('width', x.bandwidth())
            .attr('height', d => y(d.shallow_start) - y(d.shallow_end))
            .attr('fill', this.colors.shallow)
            .on('mouseover', (event, d) => {
                tooltip.style('opacity', 1);
                tooltip.html(`${d.month}<br/>Deep: ${d.deep.toFixed(1)}h<br/>Shallow: ${d.shallow.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', () => {
                tooltip.style('opacity', 0);
            });

        // X axis
        svg.append('g')
            .attr('class', 'x axis')
            .attr('transform', `translate(0,${dims.height})`)
            .call(d3.axisBottom(x));

        // Y axis
        svg.append('g')
            .attr('class', 'y axis')
            .call(d3.axisLeft(y));

        // Grid
        this.addGrid(svg, y, dims);
    }

    renderTagsChart(data) {
        this.clearChart('main-chart');
        const dims = this.getChartDimensions('main-chart');
        
        const svg = d3.select('#main-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process tag data
        const tagData = Object.entries(data.tag_breakdown).map(([tag, hours]) => ({
            tag: tag,
            hours: hours
        })).sort((a, b) => b.hours - a.hours);

        // Scales
        const x = d3.scaleBand()
            .range([0, dims.width])
            .domain(tagData.map(d => d.tag))
            .padding(0.1);

        const y = d3.scaleLinear()
            .range([dims.height, 0])
            .domain([0, d3.max(tagData, d => d.hours)]);

        // Color scale for different tags
        const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

        // Tooltip
        const tooltip = this.createTooltip();

        // Bars
        svg.selectAll('.bar')
            .data(tagData)
            .enter().append('rect')
            .attr('class', 'bar')
            .attr('x', d => x(d.tag))
            .attr('y', d => y(d.hours))
            .attr('width', x.bandwidth())
            .attr('height', d => dims.height - y(d.hours))
            .attr('fill', (d, i) => colorScale(i))
            .on('mouseover', (event, d) => {
                tooltip.style('opacity', 1);
                tooltip.html(`${d.tag}: ${d.hours.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', () => {
                tooltip.style('opacity', 0);
            });

        // X axis
        svg.append('g')
            .attr('class', 'x axis')
            .attr('transform', `translate(0,${dims.height})`)
            .call(d3.axisBottom(x))
            .selectAll('text')
            .style('text-anchor', 'end')
            .attr('dx', '-.8em')
            .attr('dy', '.15em')
            .attr('transform', 'rotate(-45)');

        // Y axis
        svg.append('g')
            .attr('class', 'y axis')
            .call(d3.axisLeft(y));

        // Grid
        this.addGrid(svg, y, dims);
    }

    renderTagDistribution(data) {
        this.clearChart('tag-chart');
        const dims = this.getChartDimensions('tag-chart');
        dims.height = 250; // Smaller height for secondary chart
        
        const svg = d3.select('#tag-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process tag data
        const tagData = Object.entries(data.tag_breakdown).map(([tag, hours]) => ({
            tag: tag,
            hours: hours
        })).sort((a, b) => b.hours - a.hours).slice(0, 8); // Top 8 tags

        // Pie chart dimensions
        const radius = Math.min(dims.width, dims.height) / 2 - 20;
        const g = svg.append('g')
            .attr('transform', `translate(${dims.width / 2},${dims.height / 2})`);

        // Pie generator
        const pie = d3.pie()
            .value(d => d.hours)
            .sort(null);

        // Arc generator
        const arc = d3.arc()
            .innerRadius(0)
            .outerRadius(radius);

        // Color scale
        const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

        // Tooltip
        const tooltip = this.createTooltip();

        // Pie slices
        const slices = g.selectAll('.slice')
            .data(pie(tagData))
            .enter().append('g')
            .attr('class', 'slice');

        slices.append('path')
            .attr('d', arc)
            .attr('fill', (d, i) => colorScale(i))
            .style('opacity', 0.8)
            .style('cursor', 'pointer')
            .on('mouseover', (event, d) => {
                d3.select(event.target).style('opacity', 1);
                tooltip.style('opacity', 1);
                tooltip.html(`${d.data.tag}: ${d.data.hours.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', (event) => {
                d3.select(event.target).style('opacity', 0.8);
                tooltip.style('opacity', 0);
            });

        // Labels (only for slices > 5%)
        slices.append('text')
            .attr('transform', d => `translate(${arc.centroid(d)})`)
            .attr('text-anchor', 'middle')
            .style('font-size', '10px')
            .style('fill', 'white')
            .style('pointer-events', 'none')
            .text(d => {
                const percentage = (d.data.hours / d3.sum(tagData, t => t.hours)) * 100;
                return percentage > 5 ? d.data.tag : '';
            });
    }

    renderTrendChart(data) {
        this.clearChart('trend-chart');
        const dims = this.getChartDimensions('trend-chart');
        dims.height = 250; // Smaller height for secondary chart
        
        const svg = d3.select('#trend-chart')
            .append('svg')
            .attr('width', dims.width + this.margin.left + this.margin.right)
            .attr('height', dims.height + this.margin.top + this.margin.bottom)
            .append('g')
            .attr('transform', `translate(${this.margin.left},${this.margin.top})`);

        // Process daily data for trend
        const dailyData = data.daily_breakdown.map(d => ({
            date: new Date(d.date),
            deep: d.deep_hours,
            cumulative: 0 // Will calculate this
        }));

        // Calculate cumulative deep work
        let cumulative = 0;
        dailyData.forEach(d => {
            cumulative += d.deep;
            d.cumulative = cumulative;
        });

        // Scales
        const x = d3.scaleTime()
            .range([0, dims.width])
            .domain(d3.extent(dailyData, d => d.date));

        const y = d3.scaleLinear()
            .range([dims.height, 0])
            .domain([0, d3.max(dailyData, d => d.cumulative)]);

        // Line generator
        const line = d3.line()
            .x(d => x(d.date))
            .y(d => y(d.cumulative))
            .curve(d3.curveMonotoneX);

        // Tooltip
        const tooltip = this.createTooltip();

        // Create gradient for line
        const gradient = svg.append('defs')
            .append('linearGradient')
            .attr('id', 'trend-gradient')
            .attr('x1', '0%')
            .attr('y1', '0%')
            .attr('x2', '100%')
            .attr('y2', '0%');

        gradient.append('stop')
            .attr('offset', '0%')
            .attr('stop-color', this.colors.deep)
            .attr('stop-opacity', 0.8);

        gradient.append('stop')
            .attr('offset', '100%')
            .attr('stop-color', this.colors.deep)
            .attr('stop-opacity', 0.3);

        // Draw the line
        svg.append('path')
            .datum(dailyData)
            .attr('class', 'line')
            .attr('d', line)
            .attr('stroke', 'url(#trend-gradient)')
            .attr('stroke-width', 3)
            .attr('fill', 'none');

        // Add dots for each data point
        svg.selectAll('.dot')
            .data(dailyData)
            .enter().append('circle')
            .attr('class', 'dot')
            .attr('cx', d => x(d.date))
            .attr('cy', d => y(d.cumulative))
            .attr('r', 4)
            .attr('stroke', this.colors.deep)
            .attr('fill', 'white')
            .style('cursor', 'pointer')
            .on('mouseover', (event, d) => {
                d3.select(event.target).attr('r', 6);
                tooltip.style('opacity', 1);
                tooltip.html(`Date: ${d.date.toLocaleDateString()}<br/>Cumulative: ${d.cumulative.toFixed(1)}h`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 28) + 'px');
            })
            .on('mouseout', (event) => {
                d3.select(event.target).attr('r', 4);
                tooltip.style('opacity', 0);
            });

        // X axis
        svg.append('g')
            .attr('class', 'x axis')
            .attr('transform', `translate(0,${dims.height})`)
            .call(d3.axisBottom(x).tickFormat(d3.timeFormat('%m/%d')));

        // Y axis
        svg.append('g')
            .attr('class', 'y axis')
            .call(d3.axisLeft(y));

        // Grid
        this.addGrid(svg, y, dims);
    }

    createTooltip() {
        return d3.select('body')
            .append('div')
            .attr('class', 'tooltip')
            .style('opacity', 0)
            .style('position', 'absolute')
            .style('background', 'white')
            .style('border', '1px solid #e2e8f0')
            .style('border-radius', '4px')
            .style('padding', '8px')
            .style('box-shadow', '0 2px 4px rgba(0,0,0,0.1)')
            .style('font-size', '12px')
            .style('pointer-events', 'none');
    }

    addGrid(svg, yScale, dims) {
        svg.append('g')
            .attr('class', 'grid')
            .attr('transform', `translate(0,${dims.height})`)
            .style('stroke-dasharray', '3,3')
            .style('opacity', 0.3)
            .call(d3.axisBottom(yScale).tickSize(-dims.height).tickFormat(''));

        svg.append('g')
            .attr('class', 'grid')
            .style('stroke-dasharray', '3,3')
            .style('opacity', 0.3)
            .call(d3.axisLeft(yScale).tickSize(-dims.width).tickFormat(''));
    }
}

// Initialize charts when D3 is ready
window.timeGenieCharts = new TimeGenieCharts();